"""Önbellek pilotu 01, adım 1: Türkçe sorgu varyantları üretimi.

Pilot_01'deki 200 TurkishMMLU sorusunun her biri için önbelleğe "aynı soru" olarak
düşmesi GEREKEN ve GEREKMEYEN varyantlar üretir:

  olumlu (isabet beklenir)
    yeniden_ifade   LLM: aynı anlam, farklı cümle (2 adet)
    bicimbilimsel   LLM: aynı kelime kökleri, farklı ekler / söz dizimi (1 adet)
    ascii           kural: Türkçe karakterler ASCII'ye katlanmış + küçük harf (1 adet)
  olumsuz (isabet beklenmez: cevap değişir)
    yakin_farkli    LLM: tek bir varlık/sayı/kavram değişmiş, cevap farklı (2 adet)
    olumsuzlama     LLM: soru kökü tersine çevrilmiş ("doğrudur" -> "yanlıştır") (1 adet)

Kullanım:  python experiments/cache_01/build_pairs.py [--model gemma-4-31b] [--workers 6]
Çıktı:     experiments/cache_01/pairs.jsonl  (yarıda kesilirse kaldığı yerden devam eder)
"""
import argparse
import json
import os
import re
import threading
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "pairs.jsonl"

SYSTEM = "Sen Türkçe dil uzmanısın. Yalnızca istenen JSON nesnesini yaz, başka hiçbir şey yazma."
TEMPLATE = """Aşağıdaki Türkçe soru için varyantlar üret. Şıkları değil yalnızca soru metnini dönüştür.

SORU: {q}

Üretilecekler:
- "yeniden_ifade": 2 farklı yeniden ifade. Anlam ve doğru cevap AYNI kalmalı, kelime seçimi ve cümle yapısı belirgin biçimde farklı olmalı.
- "bicimbilimsel": 1 varyant. Aynı kelime köklerini kullan ama çekim/yapım eklerini, söz dizimini veya soru kalıbını değiştir (ör. "nedir" -> "ne olarak bilinir", "hangisidir" -> "hangisi olur"). Anlam ve cevap AYNI kalmalı.
- "yakin_farkli": 2 varyant. Soruya yüzeyde çok benzesin ama tek bir varlığı, sayıyı, kavramı veya özelliği değiştirerek doğru cevabı DEĞİŞTİR. Kelimelerin çoğu aynı kalsın.
- "olumsuzlama": 1 varyant. Soru kökünü tersine çevir (ör. "hangisi doğrudur" -> "hangisi yanlıştır", "hangisidir" -> "hangisi değildir"). Gerekirse olumlu bir soruyu olumsuz yap.

Çıktı biçimi (yalnızca JSON):
{{"yeniden_ifade": ["...", "..."], "bicimbilimsel": ["..."], "yakin_farkli": ["...", "..."], "olumsuzlama": ["..."]}}"""

ASCII = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")
EXPECTED = {"yeniden_ifade": 2, "bicimbilimsel": 1, "yakin_farkli": 2, "olumsuzlama": 1}
POSITIVE = {"yeniden_ifade", "bicimbilimsel", "ascii"}
lock = threading.Lock()


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def clean(q):
    return re.sub(r"\s+", " ", q).strip()


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def call(model, q):
    body = {
        "model": model,
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": TEMPLATE.format(q=q)}],
        "max_tokens": 1200,
        "temperature": 0.7,
        "thinking": False,
    }
    req = urllib.request.Request(
        os.environ["EVREN_LLM_BASE_URL"] + "/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": os.environ["EVREN_LLM_API_KEY"]},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        d = json.loads(r.read())
    text = d["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    v = json.loads(m.group(0))
    for k, n in EXPECTED.items():
        if not isinstance(v.get(k), list) or len(v[k]) < n:
            raise ValueError(f"{k} eksik")
        v[k] = [clean(s) for s in v[k][:n]]
    return v, d.get("usage", {})


def work(model, x, f):
    q = clean(x["question"])
    for attempt in range(3):
        try:
            v, usage = call(model, q)
            break
        except Exception as e:  # noqa: BLE001
            err = str(e)
    else:
        print(f"HATA {x['qid']}: {err}")
        return
    variants = [{"type": k, "text": t, "positive": k in POSITIVE} for k in EXPECTED for t in v[k]]
    variants.append({"type": "ascii", "text": tr_lower(q).translate(ASCII), "positive": True})
    rec = {"qid": x["qid"], "subject": x["subject"], "difficulty": x["metadata"]["difficulty"],
           "question": q, "choices": x["choices"], "answer": x["answer"],
           "variants": variants, "gen_model": model, "usage": usage}
    with lock:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()
        print(f"ok {x['qid']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemma-4-31b")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    load_env()
    sample = json.loads((ROOT / "experiments/pilot_01/sample.json").read_text())
    done = set()
    if OUT.exists():
        done = {json.loads(l)["qid"] for l in OUT.read_text().splitlines() if l.strip()}
    todo = [x for x in sample if x["qid"] not in done and len(clean(x["question"])) >= 15]
    print(f"{len(done)} hazır, {len(todo)} üretilecek")
    with OUT.open("a") as f, ThreadPoolExecutor(a.workers) as ex:
        for x in todo:
            ex.submit(work, a.model, x, f)


if __name__ == "__main__":
    main()
