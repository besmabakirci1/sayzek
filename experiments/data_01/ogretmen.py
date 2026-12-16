"""TR-CacheBench v0, adım 3: öğretmen etiketleri (clef, EVREN /systemone, noul).

Tüm çiftler için P(aynı soru ve aynı cevap) alınır, experiments/data_01/clef_cache.jsonl'e yazılır
(anahtar = sha1(cached \\x1f query); kaldığı yerden devam eder) ve bölme dosyalarındaki teacher.clef
alanına işlenir. Bütçe: --budget CR'ye ulaşınca yeni istek atmaz.

Kullanım:  python experiments/data_01/ogretmen.py [--workers 2] [--budget 2.9] [--limit N]
"""
import argparse
import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from ortak import OUTDIR, ROOT, HERE, SPLITS, evren_post
from kur import CLEF_CACHE, key, load_clef

INSTR = "Yeni soru, önbellekteki soruyla aynı soru mu ve tam olarak aynı cevabı mı gerektirir?"
lock = threading.Lock()
spent = [0.0]
stop = [False]


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def clef(cached, query):
    body = {"model": "clef", "state": {"onbellekteki_soru": cached, "yeni_soru": query},
            "questions": {"ayni_cevap": {"type": "noul", "instructions": INSTR}}}
    d = evren_post("/systemone", body, timeout=120)  # 429'da resets_at'e göre bekler, yeniden dener
    cr = float(d.get("usage", {}).get("evren", {}).get("credits_charged_cr") or 0)
    return float(d["answers"]["ayni_cevap"]["noul"]), cr


def work(p, f, budget):
    if stop[0]:
        return
    try:
        c, cr = clef(p["cached"], p["query"])
    except Exception as e:  # noqa: BLE001
        print("HATA", p["id"], e)
        return
    with lock:
        spent[0] += cr
        if spent[0] >= budget:
            stop[0] = True
        f.write(json.dumps({"k": key(p["cached"], p["query"]), "id": p["id"], "clef": c, "cr": cr}) + "\n")
        f.flush()


def merge():
    cache = load_clef()
    n = miss = 0
    for s in SPLITS:
        path = OUTDIR / f"{s}.jsonl"
        rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        for p in rows:
            c = cache.get(key(p["cached"], p["query"]))
            if c is None:
                miss += 1
            else:
                p.setdefault("teacher", {})["clef"] = c
                n += 1
        path.write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in rows))
    print(f"teacher.clef yazılan: {n}, eksik: {miss}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--budget", type=float, default=2.9)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--merge-only", action="store_true")
    a = ap.parse_args()
    if not a.merge_only:
        load_env()
        done = set(load_clef())
        todo, seen = [], set()
        for s in SPLITS:
            for line in (OUTDIR / f"{s}.jsonl").read_text().splitlines():
                p = json.loads(line)
                k = key(p["cached"], p["query"])
                if k not in done and k not in seen:
                    seen.add(k)
                    todo.append(p)
        todo = todo[: a.limit]
        print(f"{len(done)} hazır, {len(todo)} sorgulanacak")
        t0 = time.time()
        with CLEF_CACHE.open("a") as f, ThreadPoolExecutor(min(a.workers, 6)) as ex:
            list(ex.map(lambda p: work(p, f, a.budget), todo))
        print(f"harcanan CR: {spent[0]:.4f}, süre {time.time() - t0:.0f} sn, bütçe durdu: {stop[0]}")
        with (HERE / "harcama.jsonl").open("a") as h:
            h.write(json.dumps({"adim": "clef", "n": len(todo), "cr": round(spent[0], 4),
                                "zaman": time.strftime("%Y-%m-%d %H:%M")}) + "\n")
    merge()


if __name__ == "__main__":
    main()
