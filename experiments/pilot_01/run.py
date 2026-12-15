"""Pilot deney 01: 200 TurkishMMLU sorusu × EVREN sohbet modelleri.

Her (soru, model) için doğruluk, token kullanımı, ilk token süresi (TTFT),
toplam gecikme ve EVREN yanıt başlıklarını kaydeder. Yarıda kesilirse
kaldığı yerden devam eder.

Kullanım:  python experiments/pilot_01/run.py [--n 200] [--workers 6]
Gereken:   proje kökündeki .env içinde EVREN_LLM_API_KEY, EVREN_LLM_BASE_URL
Çıktı:     experiments/pilot_01/results.jsonl, experiments/pilot_01/sample.json
"""
import argparse
import json
import os
import random
import re
import threading
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MODELS = ["gemma-4-31b", "qwen3.8-flash-next", "deepseek-v4.1-flash", "glm-5.3", "auto"]
LETTERS = "ABCDE"
# Sabit sistem istemi: sağlayıcının ön ek önbelleğinden yararlanmak için tüm isteklerde aynı.
SYSTEM = ("Sen Türkçe çoktan seçmeli soruları cevaplayan bir asistansın. "
          "Soruyu oku ve yalnızca doğru şıkkın harfini (A, B, C, D veya E) yaz. Açıklama yapma.")
HEADERS_TO_KEEP = ["x-evren-routed-model", "x-evren-routing-reason", "x-evren-quota-weight",
                   "x-evren-credits-held", "x-evren-credits-remaining", "x-request-id"]


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def build_sample(n, seed=42):
    path = HERE / "sample.json"
    if path.exists():
        return json.loads(path.read_text())
    data = json.loads((ROOT / "data/raw/turkishmmlu/turkishmmlu_sub.json").read_text())
    groups = defaultdict(list)
    for i, x in enumerate(data):
        x["qid"] = f"tmmlu-{i:04d}"
        groups[(x["subject"], x["metadata"]["difficulty"])].append(x)
    rng = random.Random(seed)
    keys = sorted(groups)
    sample = []
    # Konu × zorluk tabakalarından sırayla örnekle (tabakalı örnekleme).
    pools = {k: rng.sample(groups[k], len(groups[k])) for k in keys}
    while len(sample) < n:
        for k in keys:
            if pools[k] and len(sample) < n:
                sample.append(pools[k].pop())
    path.write_text(json.dumps(sample, ensure_ascii=False, indent=1))
    return sample


def prompt(x):
    opts = "\n".join(f"{LETTERS[i]}) {c}" for i, c in enumerate(x["choices"]))
    return f"{x['question']}\n\n{opts}\n\nCevap:"


def call(model, x):
    body = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt(x)}],
        "max_tokens": 16,
        "temperature": 0,
        "thinking": False,
        "stream": True,
        "stream_options": {"include_usage": True},
    }
    req = urllib.request.Request(
        os.environ["EVREN_LLM_BASE_URL"] + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"X-API-Key": os.environ["EVREN_LLM_API_KEY"], "Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    ttft, text, usage, served = None, [], None, None
    with urllib.request.urlopen(req, timeout=180) as r:
        hdr = {h: r.headers.get(h) for h in HEADERS_TO_KEEP}
        for raw in r:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue  # ": keep-alive" yorum satırları ve boş satırlar
            payload = line[5:].strip()
            if payload == "[DONE]":
                break
            ev = json.loads(payload)
            served = ev.get("model") or served
            if ev.get("usage"):
                usage = ev["usage"]
            for ch in ev.get("choices") or []:
                piece = (ch.get("delta") or {}).get("content")
                if piece:
                    if ttft is None:
                        ttft = time.perf_counter() - t0
                    text.append(piece)
    total = time.perf_counter() - t0
    out = "".join(text)
    m = re.search(r"\b([A-E])\b", out.upper()) or re.search(r"([A-E])", out.upper())
    pred = m.group(1) if m else None
    gold = LETTERS[x["answer"]] if isinstance(x["answer"], int) else x["answer"]
    return {"model": model, "served_model": served, "qid": x["qid"], "subject": x["subject"],
            "human_difficulty": x["metadata"]["difficulty"], "correctness_ratio": x["metadata"]["correctness_ratio"],
            "gold": gold, "pred": pred, "correct": pred == gold, "output": out,
            "ttft_s": ttft, "latency_s": total, "usage": usage, "headers": hdr, "ts": time.time()}


def call_with_retry(model, x, tries=6):
    for attempt in range(tries):
        try:
            return call(model, x)
        except urllib.error.HTTPError as e:
            msg = e.read().decode("utf-8", "replace")[:300]
            if e.code == 402:
                raise SystemExit(f"Kredi yetersiz (402): {msg}")
            if e.code in (429, 503) and attempt < tries - 1:
                time.sleep(float(e.headers.get("Retry-After") or 5 * (attempt + 1)))
                continue
            return {"model": model, "qid": x["qid"], "error": f"HTTP {e.code}: {msg}", "ts": time.time()}
        except Exception as e:  # ağ hatası, zaman aşımı
            if attempt < tries - 1:
                time.sleep(5 * (attempt + 1))
                continue
            return {"model": model, "qid": x["qid"], "error": repr(e), "ts": time.time()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--models", default=",".join(MODELS))
    args = ap.parse_args()
    load_env()
    sample = build_sample(args.n)
    out = HERE / "results.jsonl"
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                done.add((r["model"], r["qid"]))
    jobs = [(m, x) for x in sample for m in args.models.split(",") if (m, x["qid"]) not in done]
    print(f"{len(sample)} soru, {len(jobs)} çağrı yapılacak ({len(done)} tanesi zaten var)", flush=True)
    lock = threading.Lock()
    counter = [0]

    def work(job):
        r = call_with_retry(*job)
        with lock, out.open("a") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            counter[0] += 1
            if counter[0] % 50 == 0 or "error" in r:
                print(f"{counter[0]}/{len(jobs)} {r.get('error', '')[:120]}", flush=True)

    with ThreadPoolExecutor(args.workers) as ex:
        list(ex.map(work, jobs))
    print("bitti", flush=True)


if __name__ == "__main__":
    main()
