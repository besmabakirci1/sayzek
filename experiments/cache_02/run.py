"""Önbellek pilotu 02, adım 1: hazır doğrulayıcılarla isabet doğrulama puanlarının toplanması.

cache_01'deki her sorgu için en yakın önbellek sorusu (qwen3-embedding-8b, ham metin) aday kabul edilir.
Her (sorgu, aday) çifti EVREN'deki hazır doğrulayıcılara sorulur: "yeni soru önbellekteki soruyla aynı
cevabı mı gerektirir?" Puanlar scores.jsonl'e yazılır; yarıda kesilirse kaldığı yerden devam eder.

Doğrulayıcılar (hepsi 0..1 arası puan döndürür):
  reranker    qwen3-reranker-8b, eşdeğerlik talimatıyla (/v1/rerank)
  clef        Cloudflare/clef karar modeli, noul sorusu (/v1/systemone)
  laya        laya (mmBERT, Türkçe ince ayar) karar modeli, noul sorusu (/v1/systemone)
  glm         glm-5.3 hakemi, düşünme kapalı, EVET/HAYIR (/v1/chat/completions)
  deepseek    deepseek-v4.1-flash hakemi, düşünme kapalı, EVET/HAYIR
Varyantları gemma-4-31b ürettiği için gemma hakem olarak kullanılmaz (kendi çıktısını yargılama yanlılığı).

Kullanım:  python experiments/cache_02/run.py [--verifiers reranker clef ...] [--limit N] [--workers 8]
"""
import argparse
import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
C1 = ROOT / "experiments/cache_01"
OUT = HERE / "scores.jsonl"
EMB_MODEL = "qwen3-embedding-8b"

INSTR_EN = "Given a cached question, judge whether the new question is the same question and requires exactly the same answer"
INSTR_TR = "Yeni soru, önbellekteki soruyla aynı soru mu ve tam olarak aynı cevabı mı gerektirir?"
JUDGE_SYS = ("Sen bir anlamsal önbellek doğrulayıcısısın. Önbellekteki bir soru ile yeni bir soru verilecek. "
             "Önbellekteki sorunun cevabı yeni soruya da AYNEN doğru cevap olacaksa EVET, cevap değişecekse "
             "ya da emin değilsen HAYIR yaz. Yalnızca EVET ya da HAYIR yaz.")
JUDGES = {"glm": "glm-5.3", "deepseek": "deepseek-v4.1-flash"}
VERIFIERS = ["reranker", "clef", "laya", *JUDGES]
lock = threading.Lock()


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def post(path, body, timeout=180):
    req = urllib.request.Request(
        os.environ["EVREN_LLM_BASE_URL"] + path, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": os.environ["EVREN_LLM_API_KEY"]})
    for attempt in range(5):
        try:
            t0 = time.perf_counter()
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.loads(r.read())
            return d, time.perf_counter() - t0
        except Exception:  # noqa: BLE001
            if attempt == 4:
                raise
            time.sleep(2 ** attempt)


def credits(d):
    return float(d.get("usage", {}).get("evren", {}).get("credits_charged_cr") or 0)


def verify(name, cached, query):
    if name == "reranker":
        d, sec = post("/rerank", {"model": "qwen3-reranker-8b", "instruction": INSTR_EN,
                                  "query": cached, "documents": [query]})
        return d["results"][0]["relevance_score"], sec, credits(d)
    if name in ("clef", "laya"):
        d, sec = post("/systemone", {"model": name,
                                     "state": {"onbellekteki_soru": cached, "yeni_soru": query},
                                     "questions": {"ayni_cevap": {"type": "noul", "instructions": INSTR_TR}}})
        return d["answers"]["ayni_cevap"]["noul"], sec, credits(d)
    d, sec = post("/chat/completions", {
        "model": JUDGES[name], "temperature": 0, "max_tokens": 5, "thinking": False,
        "messages": [{"role": "system", "content": JUDGE_SYS},
                     {"role": "user", "content": f"ÖNBELLEKTEKİ SORU: {cached}\n\nYENİ SORU: {query}"}]})
    text = (d["choices"][0]["message"]["content"] or "").strip().upper()
    score = 1.0 if text.startswith("EVET") else 0.0 if text.startswith("HAYIR") else None
    return score, sec, credits(d)


def build_pairs():
    """cache_01 verisinden (sorgu, en yakın aday) çiftleri."""
    recs = [json.loads(l) for l in (C1 / "pairs.jsonl").read_text().splitlines() if l.strip()]
    cache = [r["question"] for r in recs]
    rows = []
    for i, r in enumerate(recs):
        for j, v in enumerate(r["variants"]):
            rows.append({"id": f"{r['qid']}#{j}", "src": i, "type": v["type"], "positive": v["positive"],
                         "query": v["text"]})
    C = np.load(C1 / f"emb/{EMB_MODEL}__ham.npy")
    Q = np.load(C1 / f"emb/{EMB_MODEL}__ham__q.npy")
    assert len(Q) == len(rows) and len(C) == len(cache)
    S = Q @ C.T
    top = S.argmax(1)
    for k, row in enumerate(rows):
        row["cand"] = int(top[k])
        row["cand_text"] = cache[top[k]]
        row["sim"] = float(S[k, top[k]])
        # Doğru isabet: olumlu varyant VE aday kendi kaynağı
        row["label"] = bool(row["positive"] and top[k] == row["src"])
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verifiers", nargs="+", default=VERIFIERS)
    ap.add_argument("--limit", type=int, default=None, help="ilk N çift (deneme için)")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    load_env()
    rows = build_pairs()[: a.limit]
    done = set()
    if OUT.exists():
        done = {(x["id"], x["verifier"]) for x in map(json.loads, OUT.read_text().splitlines()) if x.get("score") is not None}
    todo = [(r, v) for v in a.verifiers for r in rows if (r["id"], v) not in done]
    print(f"{len(rows)} çift, {len(done)} hazır puan, {len(todo)} istek yapılacak")
    stats = {"n": 0, "cr": 0.0, "err": 0}

    def work(r, v):
        try:
            score, sec, cr = verify(v, r["cand_text"], r["query"])
        except Exception as e:  # noqa: BLE001
            with lock:
                stats["err"] += 1
                print(f"HATA {v} {r['id']}: {str(e)[:120]}")
            return
        with lock, OUT.open("a") as f:
            f.write(json.dumps({"id": r["id"], "verifier": v, "score": score, "seconds": round(sec, 3),
                                "cr": cr}, ensure_ascii=False) + "\n")
            stats["n"] += 1
            stats["cr"] += cr
            if stats["n"] % 200 == 0:
                print(f"  {stats['n']}/{len(todo)}  harcanan {stats['cr']:.3f} CR")

    with ThreadPoolExecutor(a.workers) as ex:
        for r, v in todo:
            ex.submit(work, r, v)
    print(f"bitti: {stats['n']} puan, {stats['err']} hata, {stats['cr']:.3f} CR")


if __name__ == "__main__":
    main()
