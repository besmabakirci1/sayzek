"""Orkestratör: doğrulamalı önbellek + yönlendirme hattı.

  istek ─▶ önbelleklenebilir mi? ──hayır──▶ LLM                                   katman: not_cacheable
            │ evet
            ▼
          gömme ─▶ kiracı bölümünde en yakın k aday, sim ≥ τ ? ──hayır──▶ LLM     katman: embedding
            ▼
          sözcüksel kural itirazı? ──evet──▶ LLM                                  katman: rule
            ▼
          küçük doğrulayıcı p:  p ≥ θ_yüksek ─▶ ÖNBELLEK                          katman: small
                                p < θ_düşük  ─▶ LLM                               katman: small
                                arası (gri)  ─▼
          gri doğrulayıcı (clef):  seri       : önce clef, "farklı" ise LLM
                                   spekülatif : clef ile LLM aynı anda; clef "aynı" derse LLM iptal
                                                (LLM clef'ten önce biterse LLM cevabı döner: llm_race)

Iska durumunda yanıt (finish_reason == "stop") önbelleğe yazılır. Her istek için bir JSONL kaydı tutulur.
Kayıtta sorgu metni yoktur (KVKK): yalnızca SHA-256 özetinin başı ve uzunluk.
"""
import asyncio
import hashlib
import json
import time
import unicodedata
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import AsyncIterator

from . import evren as ev
from .cache import CacheStore, Candidate
from .calibration import Thresholds
from .verifiers.base import Verifier
from .verifiers.rule import RuleVerifier

_END = object()


def _ms(t0: float) -> float:
    return round(1000 * (time.perf_counter() - t0), 2)


def extract(body: dict) -> tuple[bool, str, str]:
    """(önbelleklenebilir, sorgu metni, bağlam özeti).

    Yalnızca tek kullanıcı mesajlı (sistem istemi serbest), araçsız, n=1 istekler önbelleklenir. Bağlam özeti
    sistem/geliştirici mesajları ve response_format'tan çıkarılır: farklı bağlamda isabet olmaz.
    """
    msgs = body.get("messages") or []
    if body.get("tools") or body.get("functions") or (body.get("n") or 1) != 1:
        return False, "", ""
    users = [m for m in msgs if m.get("role") == "user"]
    sys_msgs = [m for m in msgs if m.get("role") in ("system", "developer")]
    if len(users) != 1 or len(users) + len(sys_msgs) != len(msgs):
        return False, "", ""
    c = users[0].get("content")
    if isinstance(c, list):  # içerik parçaları: yalnızca metin ise birleştir
        if any(p.get("type") != "text" for p in c):
            return False, "", ""
        c = "\n".join(p.get("text", "") for p in c)
    if not isinstance(c, str) or not c.strip():
        return False, "", ""
    ctx_src = json.dumps([[m.get("role"), m.get("content")] for m in sys_msgs] + [body.get("response_format")],
                         ensure_ascii=False, sort_keys=True)
    return True, c, hashlib.sha256(ctx_src.encode()).hexdigest()[:16]


def completion_from_cache(cand: Candidate, req_model: str) -> dict:
    return {"id": f"sayzek-{uuid.uuid4().hex[:16]}", "object": "chat.completion", "created": int(time.time()),
            "model": cand.entry.model or req_model,
            "choices": [{"index": 0, "message": {"role": "assistant", "content": cand.entry.answer},
                         "finish_reason": "stop"}],
            "usage": {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            "sayzek": {"cache": "hit", "entry_id": cand.entry.id, "sim": round(cand.sim, 4)}}


def chunks_from_cache(resp: dict) -> list[dict]:
    base = {k: resp[k] for k in ("id", "created", "model")} | {"object": "chat.completion.chunk"}
    text = resp["choices"][0]["message"]["content"]
    return [base | {"choices": [{"index": 0, "delta": {"role": "assistant", "content": text}, "finish_reason": None}]},
            base | {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}]


@dataclass
class Outcome:
    hit: bool
    layer: str
    model: str
    decision_ms: float
    record: dict
    response: dict | None = None                 # akışsız
    stream: AsyncIterator[dict] | None = None    # akışlı: chat.completion.chunk sözlükleri


@dataclass
class Pipeline:
    client: "ev.EvrenClient"
    embedder: object
    store: CacheStore
    router: object
    thresholds: Thresholds
    small: Verifier | None = None
    gray: Verifier | None = None
    mode: str = "spekulatif"          # seri | spekulatif
    top_k: int = 3
    rule_veto: bool = True
    log_path: Path | None = None
    _rule: RuleVerifier = field(default_factory=RuleVerifier)

    # ------------------------------------------------------------ yardımcılar
    async def _metered(self, coro):
        """coro'yu ayrı görevde çalıştırır; (sonuç, ms, CR) döner."""
        async def run():
            acc = ev.cost_scope()
            t0 = time.perf_counter()
            out = await coro
            return out, _ms(t0), round(sum(acc.values()), 6)
        return await asyncio.create_task(run())

    def _log(self, rec: dict):
        if self.log_path is None:
            return
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        with self.log_path.open("a") as f:
            f.write(json.dumps(rec, ensure_ascii=False, default=float) + "\n")

    def _store(self, rec, tenant, vec, qtext, ctx, answer, model):
        if vec is None or not answer:
            return
        e = self.store.add(tenant, vec, qtext, answer, ctx=ctx, model=model)
        rec["stored_entry"] = e.id

    # ------------------------------------------------------------ ana akış
    async def handle(self, body: dict, tenant: str, stream: bool = False) -> Outcome:
        t0 = time.perf_counter()
        th = self.thresholds
        rec = {"ts": time.time(), "id": uuid.uuid4().hex[:16], "tenant": tenant, "mode": self.mode,
               "stream": stream, "hit": False, "layer": None, "model": None, "sim": None, "entry_id": None,
               "scores": {}, "ms": {}, "cr": {}, "error": None}
        cacheable, qtext, ctx = extract(body)
        qtext = unicodedata.normalize("NFC", qtext)  # aynı metin farklı Unicode biçimleriyle gelebilir
        rec["cacheable"] = cacheable
        vec, gray_cand = None, None
        if not cacheable:
            rec["layer"] = "not_cacheable"
        else:
            rec["query_sha"] = hashlib.sha256(qtext.encode()).hexdigest()[:12]
            rec["query_len"] = len(qtext)
            emb, rec["ms"]["embed"], rec["cr"]["embed"] = await self._metered(self.embedder.aembed([qtext]))
            vec = emb[0]
            ts = time.perf_counter()
            near = self.store.search(tenant, vec, self.top_k, ctx)
            rec["ms"]["search"] = _ms(ts)
            rec["sim"] = round(near[0].sim, 5) if near else None
            cands = [c for c in near if c.sim >= th.tau]
            if not cands:
                rec["layer"] = "embedding"
            else:
                gray_cand = await self._local_layers(rec, cands, qtext)
                if rec["hit"]:
                    resp = completion_from_cache(rec.pop("_cand"), body.get("model") or "")
                    return self._finish_hit(rec, resp, t0, stream)
        # gri bölge ya da ıska
        model = self.router.choose(body)
        rec["model"] = model
        llm_body = {**body, "model": model}
        if gray_cand is not None and self.gray is not None:
            return await self._gray_and_llm(rec, gray_cand, qtext, llm_body, stream, t0, tenant, vec, ctx)
        if gray_cand is not None:
            rec["layer"] = "small"  # gri bölge var ama gri doğrulayıcı yok: güvenli taraf, ret
        return await self._llm(rec, llm_body, stream, t0, tenant, vec, qtext, ctx)

    async def _local_layers(self, rec, cands, qtext):
        """Kural ve küçük doğrulayıcı. İsabette rec['hit']=True ve rec['_cand']; gri bölgede aday döner."""
        if self.rule_veto:
            ok = self._rule.score([(c.entry.text, qtext) for c in cands])
            rec["scores"]["kural"] = ok.tolist()
            cands = [c for c, o in zip(cands, ok) if o >= 1]
            if not cands:
                rec["layer"] = "rule"
                return None
        if self.small is None:
            return cands[0]  # en benzer aday gri bölgeye
        th = self.thresholds
        p, rec["ms"]["small"], rec["cr"]["small"] = await self._metered(
            self.small.ascore([(c.entry.text, qtext) for c in cands]))
        rec["scores"]["small"] = [round(float(x), 5) for x in p]
        i = int(p.argmax())
        if p[i] >= th.theta_high:
            rec.update(hit=True, layer="small", entry_id=cands[i].entry.id, sim=round(cands[i].sim, 5))
            rec["_cand"] = cands[i]
            return None
        gray = [(c, s) for c, s in zip(cands, p) if th.theta_low <= s < th.theta_high]
        if not gray:
            rec["layer"] = "small"
            return None
        return max(gray, key=lambda x: x[1])[0]

    def _finish_hit(self, rec, resp, t0, stream):
        rec["ms"]["decision"] = rec["ms"]["total"] = _ms(t0)
        rec["model"] = resp["model"]
        rec["cr"]["total"] = round(sum(rec["cr"].values()), 6)
        self._log(rec)
        out = Outcome(True, rec["layer"], resp["model"], rec["ms"]["decision"], rec)
        if stream:
            async def gen():
                for c in chunks_from_cache(resp):
                    yield c
            out.stream = gen()
        else:
            out.response = resp
        return out

    async def _gray_score(self, cand, qtext):
        try:
            s, ms, cr = await self._metered(self.gray.ascore([(cand.entry.text, qtext)]))
            return float(s[0]), ms, cr, None
        except Exception as e:  # noqa: BLE001  gri doğrulayıcı hatası: güvenli taraf (ret)
            return 0.0, None, 0.0, f"{type(e).__name__}: {str(e)[:200]}"

    async def _gray_and_llm(self, rec, cand, qtext, llm_body, stream, t0, tenant, vec, ctx):
        th = self.thresholds
        rec["entry_id"], rec["sim"] = cand.entry.id, round(cand.sim, 5)
        gname = self.gray.name

        def take_gray(res):
            s, ms, cr, err = res
            rec["scores"][gname] = round(s, 5)
            rec["ms"]["gray"], rec["cr"]["gray"] = ms, cr
            if err:
                rec["error"] = f"gri: {err}"
            return s >= th.theta_gray

        if self.mode == "seri":
            if take_gray(await self._gray_score(cand, qtext)):
                rec.update(hit=True, layer=gname)
                return self._finish_hit(rec, completion_from_cache(cand, llm_body["model"]), t0, stream)
            rec["layer"] = gname
            return await self._llm(rec, llm_body, stream, t0, tenant, vec, qtext, ctx)

        # spekülatif-paralel
        gray_task = asyncio.create_task(self._gray_score(cand, qtext))
        if stream:
            q: asyncio.Queue = asyncio.Queue()
            llm_task = asyncio.create_task(self._pump(llm_body, q))
        else:
            llm_task = asyncio.create_task(self._metered(self.client.chat(llm_body)))
        t_llm = time.perf_counter()
        done, _ = await asyncio.wait({gray_task, llm_task}, return_when=asyncio.FIRST_COMPLETED)
        if gray_task in done:
            if take_gray(gray_task.result()):
                llm_task.cancel()
                rec.update(hit=True, layer=gname, llm_cancelled=True)
                return self._finish_hit(rec, completion_from_cache(cand, llm_body["model"]), t0, stream)
            rec["layer"] = gname
        else:
            # LLM (ya da akışın tamamı) clef'ten önce bitti: taze cevap dön, clef'i iptal et
            gray_task.cancel()
            rec["layer"] = "llm_race"
        if stream:
            rec["ms"]["decision"] = _ms(t0)
            return self._stream_outcome(rec, q, llm_task, t0, t_llm, tenant, vec, qtext, ctx)
        try:
            resp, rec["ms"]["llm"], cr = await llm_task
        except Exception as e:  # noqa: BLE001
            rec["error"] = f"llm: {type(e).__name__}: {str(e)[:200]}"
            rec["ms"]["total"] = _ms(t0)
            self._log(rec)
            raise
        return self._finish_llm(rec, resp, cr, t0, tenant, vec, qtext, ctx)

    # ------------------------------------------------------------ LLM
    async def _pump(self, body, q: asyncio.Queue):
        """LLM akışını kuyruğa aktarır. İptal edilirse HTTP akışı kapanır (üretim durur)."""
        try:
            async for e in self.client.chat_stream(body):
                await q.put(e)
            await q.put(_END)
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001
            await q.put(e)

    async def _llm(self, rec, body, stream, t0, tenant, vec, qtext, ctx):
        if stream:
            q: asyncio.Queue = asyncio.Queue()
            t_llm = time.perf_counter()
            task = asyncio.create_task(self._pump(body, q))
            rec["ms"]["decision"] = _ms(t0)
            return self._stream_outcome(rec, q, task, t0, t_llm, tenant, vec, qtext, ctx)
        rec["ms"]["decision"] = _ms(t0)
        try:
            resp, rec["ms"]["llm"], cr = await self._metered(self.client.chat(body))
        except Exception as e:  # noqa: BLE001
            rec["error"] = f"llm: {type(e).__name__}: {str(e)[:200]}"
            rec["ms"]["total"] = _ms(t0)
            self._log(rec)
            raise
        return self._finish_llm(rec, resp, cr, t0, tenant, vec, qtext, ctx)

    def _finish_llm(self, rec, resp, cr, t0, tenant, vec, qtext, ctx):
        rec["cr"]["llm"] = cr or ev.credits_of(resp)
        ch = (resp.get("choices") or [{}])[0]
        if ch.get("finish_reason") == "stop":
            self._store(rec, tenant, vec, qtext, ctx, (ch.get("message") or {}).get("content"), resp.get("model") or rec["model"])
        rec["ms"]["total"] = _ms(t0)
        rec["cr"]["total"] = round(sum(v for v in rec["cr"].values() if v), 6)
        self._log(rec)
        return Outcome(False, rec["layer"], rec["model"], rec["ms"].get("decision", rec["ms"]["total"]), rec,
                       response=resp)

    def _stream_outcome(self, rec, q, task, t0, t_llm, tenant, vec, qtext, ctx):
        async def gen():
            parts, finish, cr, model = [], None, 0.0, rec["model"]
            first = True
            try:
                while True:
                    item = await q.get()
                    if item is _END:
                        break
                    if isinstance(item, Exception):
                        raise item
                    if first:
                        rec["ms"]["llm_ttft"] = _ms(t_llm)
                        first = False
                    model = item.get("model") or model
                    if item.get("usage"):
                        cr += ev.credits_of(item)
                    for c in item.get("choices") or []:
                        parts.append((c.get("delta") or {}).get("content") or "")
                        finish = c.get("finish_reason") or finish
                    yield item
                rec["cr"]["llm"] = round(cr, 6)
                if finish == "stop":
                    self._store(rec, tenant, vec, qtext, ctx, "".join(parts), model)
            except BaseException as e:
                rec["error"] = rec["error"] or f"llm: {type(e).__name__}"
                raise
            finally:
                task.cancel()
                rec["ms"]["llm"] = _ms(t_llm)
                rec["ms"]["total"] = _ms(t0)
                rec["cr"]["total"] = round(sum(v for k, v in rec["cr"].items() if k != "total" and v), 6)
                self._log(rec)
        return Outcome(False, rec["layer"], rec["model"], rec["ms"]["decision"], rec, stream=gen())
