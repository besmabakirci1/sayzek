"""EVREN LLM ağ geçidi için asenkron istemci.

- Kimlik: X-API-Key başlığı. Anahtar yalnızca kurucuya verilir (Settings/.env'den); hiçbir yerde loglanmaz,
  repr çıktısında görünmez.
- Model başına eşzamanlılık sınırı (asyncio.Semaphore).
- 429/502/503/504 ve bağlantı hatalarında üstel geri çekilme (Retry-After başlığına uyulur).
- Maliyet muhasebesi: her yanıttaki usage.evren.credits_charged_cr toplanır (Ledger).
- /chat/completions akışı: async üreteç; tüketici döngüyü bırakırsa (iptal) HTTP bağlantısı kapanır.
"""
import asyncio
import json
import random
from collections import defaultdict
from contextvars import ContextVar
from dataclasses import dataclass, field
from datetime import datetime, time as dtime
from typing import Any, AsyncIterator
from zoneinfo import ZoneInfo

import httpx
import numpy as np

RETRY_STATUS = {429, 502, 503, 504}
# İstek başına maliyet: bir görev (task) içinde cost_scope() çağrılırsa o görevdeki EVREN çağrılarının CR'si
# döndürülen sözlükte toplanır. Görevler bağlamı kopyaladığı için eşzamanlı istekler birbirine karışmaz.
_SCOPE: ContextVar[dict | None] = ContextVar("evren_cost_scope", default=None)


def cost_scope() -> dict:
    acc = defaultdict(float)
    _SCOPE.set(acc)
    return acc


class EvrenError(RuntimeError):
    """EVREN'den yeniden denenemeyen ya da denemeleri tükenen hata."""

    def __init__(self, status: int | None, message: str):
        super().__init__(f"EVREN {status}: {message}")
        self.status = status


def credits_of(d: dict) -> float:
    """Yanıttaki faturalanan kredi (CR). Alan yoksa 0."""
    try:
        return float(((d.get("usage") or {}).get("evren") or {}).get("credits_charged_cr") or 0)
    except (TypeError, ValueError):
        return 0.0


@dataclass
class Ledger:
    """Harcama defteri: toplam ve model başına CR, çağrı sayısı."""
    total_cr: float = 0.0
    by_model: dict = field(default_factory=lambda: defaultdict(float))
    calls: dict = field(default_factory=lambda: defaultdict(int))

    def add(self, model: str, cr: float):
        scope = _SCOPE.get()
        if scope is not None:
            scope[model] += cr
        self.total_cr += cr
        self.by_model[model] += cr
        self.calls[model] += 1


class EvrenClient:
    def __init__(self, base_url: str, api_key: str, *, timeout: float = 120.0, max_retries: int = 4,
                 concurrency: int = 8, concurrency_overrides: dict[str, int] | None = None,
                 global_concurrency: int = 4,
                 backoff_base: float = 0.5, backoff_max: float = 20.0,
                 transport: httpx.AsyncBaseTransport | None = None):
        if not api_key:
            raise ValueError("EVREN API anahtarı yok (EVREN_LLM_API_KEY)")
        self.base_url = base_url.rstrip("/")
        self._key = api_key
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_base, self.backoff_max = backoff_base, backoff_max
        self._conc, self._conc_over = concurrency, dict(concurrency_overrides or {})
        self._sems: dict[str, asyncio.Semaphore] = {}
        # EVREN yoğunlukta hesap başına TÜM modellerde toplam eşzamanlı istek sınırı uygular (429 fair_share).
        self._global_n = global_concurrency
        self._global = asyncio.Semaphore(global_concurrency)
        self._transport = transport
        self._http = httpx.AsyncClient(base_url=self.base_url, timeout=timeout, transport=transport,
                                       headers={"X-API-Key": api_key, "Content-Type": "application/json"})
        self.ledger = Ledger()
        self._models: list[dict] | None = None

    def __repr__(self):
        return f"EvrenClient(base_url={self.base_url!r}, key=***)"

    def clone(self) -> "EvrenClient":
        """Aynı ayarlarla yeni istemci (başka bir olay döngüsünde kullanmak için)."""
        return EvrenClient(self.base_url, self._key, timeout=self.timeout, max_retries=self.max_retries,
                           concurrency=self._conc, concurrency_overrides=self._conc_over,
                           global_concurrency=self._global_n, backoff_base=self.backoff_base, backoff_max=self.backoff_max,
                           transport=self._transport)

    async def aclose(self):
        await self._http.aclose()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self.aclose()

    # ------------------------------------------------------------ altyapı
    def _sem(self, model: str) -> asyncio.Semaphore:
        if model not in self._sems:
            self._sems[model] = asyncio.Semaphore(self._conc_over.get(model, self._conc))
        return self._sems[model]

    @staticmethod
    def _retry_hint(r: httpx.Response) -> str | None:
        """Retry-After başlığı ya da EVREN 429 gövdesindeki error.evren.resets_at (saniyeye çevrilir)."""
        if r.headers.get("retry-after"):
            return r.headers["retry-after"]
        try:
            resets = r.json()["error"]["evren"]["resets_at"]
            dt = datetime.fromisoformat(resets.replace("Z", "+00:00"))
            return str(max(0.0, (dt - datetime.now(dt.tzinfo)).total_seconds()))
        except Exception:  # noqa: BLE001  gövde JSON değil ya da alan yok
            return None

    def _delay(self, attempt: int, retry_after: str | None) -> float:
        if retry_after:
            try:
                return min(float(retry_after), self.backoff_max)
            except ValueError:
                pass
        d = min(self.backoff_base * 2 ** attempt, self.backoff_max)
        return d * (0.5 + random.random() / 2)  # eşit dağılımlı titreşim (jitter)

    async def _post(self, path: str, body: dict, model: str) -> dict:
        async with self._sem(model), self._global:
            for attempt in range(self.max_retries + 1):
                try:
                    r = await self._http.post(path, json=body)
                except (httpx.TransportError, httpx.TimeoutException) as e:
                    if attempt == self.max_retries:
                        raise EvrenError(None, f"bağlantı hatası: {type(e).__name__}") from e
                    await asyncio.sleep(self._delay(attempt, None))
                    continue
                if r.status_code in RETRY_STATUS and attempt < self.max_retries:
                    await asyncio.sleep(self._delay(attempt, self._retry_hint(r)))
                    continue
                if r.status_code >= 400:
                    raise EvrenError(r.status_code, r.text[:300])
                d = r.json()
                self.ledger.add(model, credits_of(d))
                return d
        raise AssertionError("ulaşılamaz")

    # ------------------------------------------------------------ uç noktalar
    async def chat(self, body: dict) -> dict:
        """Akışsız /chat/completions; yanıt sözlüğü aynen döner."""
        body = {**body, "stream": False}
        return await self._post("/chat/completions", body, body["model"])

    async def chat_stream(self, body: dict) -> AsyncIterator[dict]:
        """Akışlı /chat/completions. Her SSE olayını sözlük olarak verir.

        Yeniden deneme yalnızca ilk bayttan önce yapılır. Tüketici üreteci kapatırsa (break, görev iptali)
        bağlantı kapanır ve model üretimi durur. Son olaydaki usage maliyet defterine işlenir.
        """
        model = body["model"]
        body = {**body, "stream": True, "stream_options": {"include_usage": True}}
        started = False
        async with self._sem(model), self._global:
            for attempt in range(self.max_retries + 1):
                try:
                    async with self._http.stream("POST", "/chat/completions", json=body) as r:
                        if r.status_code in RETRY_STATUS and attempt < self.max_retries:
                            await r.aread()
                            await asyncio.sleep(self._delay(attempt, self._retry_hint(r)))
                            continue
                        if r.status_code >= 400:
                            raise EvrenError(r.status_code, (await r.aread()).decode("utf-8", "replace")[:300])
                        async for line in r.aiter_lines():
                            if not line.startswith("data:"):
                                continue  # boş satır, ": keep-alive"
                            payload = line[5:].strip()
                            if payload == "[DONE]":
                                break
                            ev = json.loads(payload)
                            if ev.get("usage"):
                                self.ledger.add(model, credits_of(ev))
                            started = True
                            yield ev
                        return
                except (httpx.TransportError, httpx.TimeoutException) as e:
                    # Akış başladıktan sonra yeniden denemek içeriği çoğaltır: hata yukarı çıkar.
                    if started or attempt == self.max_retries:
                        raise EvrenError(None, f"bağlantı hatası: {type(e).__name__}") from e
                    await asyncio.sleep(self._delay(attempt, None))

    async def embeddings(self, model: str, inputs: list[str], batch: int = 64) -> np.ndarray:
        out = []
        for i in range(0, len(inputs), batch):
            d = await self._post("/embeddings", {"model": model, "input": inputs[i:i + batch]}, model)
            out += [x["embedding"] for x in sorted(d["data"], key=lambda x: x["index"])]
        return np.array(out, dtype=np.float32)

    async def rerank(self, model: str, query: str, documents: list[str], instruction: str | None = None) -> list[float]:
        body = {"model": model, "query": query, "documents": documents}
        if instruction:
            body["instruction"] = instruction
        d = await self._post("/rerank", body, model)
        scores = [0.0] * len(documents)
        for x in d["results"]:
            scores[x["index"] if "index" in x else 0] = float(x["relevance_score"])
        return scores

    async def systemone(self, model: str, state: Any, questions: dict) -> dict:
        """Karar modelleri (clef, laya). Dönüş: answers sözlüğü."""
        d = await self._post("/systemone", {"model": model, "state": state, "questions": questions}, model)
        return d["answers"]

    async def models(self, refresh: bool = False) -> list[dict]:
        if self._models is None or refresh:
            r = await self._http.get("/models")
            if r.status_code >= 400:
                raise EvrenError(r.status_code, r.text[:300])
            self._models = r.json().get("data", [])
        return self._models

    async def pricing(self, model: str) -> dict | None:
        for m in await self.models():
            if m.get("id") == model:
                return m.get("pricing")
        return None


def is_peak(pricing: dict | None, now: datetime | None = None) -> bool:
    """/models'taki pricing.peak bilgisine göre şu an yoğun saat mi (fiyat ×multiplier)."""
    peak = (pricing or {}).get("peak")
    if not peak:
        return False
    tz = ZoneInfo(peak.get("timezone", "Europe/Istanbul"))
    now = (now or datetime.now(tz)).astimezone(tz)
    if now.date().isoformat() in peak.get("excluded_dates", []):
        return False
    if now.isoweekday() not in peak.get("days", []):
        return False
    start = dtime.fromisoformat(peak["start"])
    end = dtime.fromisoformat(peak["end"])
    return start <= now.time() < end
