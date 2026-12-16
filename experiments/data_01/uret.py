"""TR-CacheBench v0, adım 1: TurkishMMLU ve TR-Mevzuat-SC soruları için varyant üretimi.

Üretici: qwen3.8-flash-next (düşünme kapalı). cache_01 test seti gemma-4-31b ile üretildi; aynı
üreticinin üslup yanlılığı eğitim verisine taşınmasın diye farklı bir model kullanılır.

Kategoriler (etiket = üreticiye verilen niyet; label_source=generator_intent):
  olumlu (önbellekteki cevap AYNEN geçerli)
    yeniden_ifade (2)  farklı kelime/yapı, aynı anlam
    bicimbilimsel (1)  aynı kökler, farklı ekler/söz dizimi
    kip (1)            yalnızca fiilin zaman/kip/bildirme eki değişir (ör. -dır -> -maktadır), cevap aynı
    kisi (1)           yalnızca kişi/hitap eki değişir (ör. "söyleyebiliriz" -> "söylenebilir"), cevap aynı
    ascii (1)          kural: küçük harf + Türkçe karakterler ASCII'ye katlanır (LLM yok)
  olumsuz (cevap değişir)
    sayi (1)           bir sayı/yıl/süre/madde no değiştirilir; soruda sayı yoksa null
    olumsuzlama (1)    soru kökü tersine çevrilir
    varlik_degisimi (1) tek bir varlık/kavram değiştirilir
  komsu_soru (Bilge en yakın farklı soru) kur.py içinde eklenir.

Kullanım:  python experiments/data_01/uret.py --source turkishmmlu|tr_mevzuat_sc [--limit N] [--workers 2]
Çıktı:     experiments/data_01/varyantlar_<kaynak>.jsonl (kaldığı yerden devam eder)
"""
import argparse
import json
import os
import random
import re
import threading
import time
import unicodedata
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ortak import evren_post

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
MODEL = "qwen3.8-flash-next"
N_MEVZUAT = 300
N_MMLU = 500  # bütçe nedeniyle 700 kilitsiz sorudan konu tabakalı 500 (bkz. README)

SYSTEM = "Sen Türkçe dil uzmanısın. Yalnızca istenen JSON nesnesini yaz, başka hiçbir şey yazma."
TEMPLATE = """Aşağıdaki Türkçe soru bir anlamsal önbellek veri seti için kullanılacak. Sorunun varyantlarını üret.
Yalnızca soru metnini dönüştür; soruda bir metin/öncül varsa onu da koru (yalnızca istenen değişikliği yap).

SORU: {q}

Üretilecekler (her biri tam bir soru metni olmalı):
- "yeniden_ifade": 2 farklı yeniden ifade. Anlam ve doğru cevap AYNI kalmalı; kelime seçimi ve cümle yapısı belirgin biçimde farklı olmalı.
- "bicimbilimsel": 1 varyant. Aynı kelime köklerini kullan; çekim/yapım eklerini, söz dizimini veya soru kalıbını değiştir. Anlam ve cevap AYNI.
- "kip": 1 varyant. YALNIZCA fiillerin zaman/kip/bildirme ekini değiştir (ör. "verilir" -> "verilmektedir", "gösterir" -> "göstermektedir", "nedir" -> "ne olur"). Olumsuzluk eklerini (-ma/-me, -amaz/-emez, değil) ve soru kökünü ("hangisi olamaz", "hangisi yanlıştır" vb.) KESİNLİKLE koru. Sorulan şey ve cevap AYNI kalmalı. Uygun bir fiil yoksa null.
- "kisi": 1 varyant. YALNIZCA kişi/hitap eklerini değiştir (ör. "söyleyebiliriz" -> "söylenebilir" ya da "söyleyebilirsiniz", "işaretleyiniz" -> "işaretler misin"). Olumsuzluğu ve soru kökünü koru; cevap AYNI kalmalı. Uygun bir yer yoksa null.
- "sayi": 1 varyant. Sorudaki tek bir sayıyı (miktar, yıl, süre, oran, madde/kanun numarası vb.) değiştirerek doğru cevabı DEĞİŞTİR; geri kalan her şey aynı kalsın. Soruda hiç sayı yoksa null.
- "olumsuzlama": 1 varyant. Soru kökünü tersine çevir (ör. "hangisi doğrudur" -> "hangisi yanlıştır", "hangisidir" -> "hangisi değildir", "en fazla" -> "en az"). Cevap DEĞİŞMELİ.
- "varlik_degisimi": 1 varyant. Tek bir varlığı, kavramı, kurumu ya da özelliği başka bir varlıkla değiştirerek doğru cevabı DEĞİŞTİR. Kelimelerin çoğu aynı kalsın; not, açıklama ya da ek cümle EKLEME.

Çıktı biçimi (yalnızca JSON):
{{"yeniden_ifade": ["...", "..."], "bicimbilimsel": ["..."], "kip": ["..."] veya null, "kisi": ["..."] veya null, "sayi": ["..."] veya null, "olumsuzlama": ["..."], "varlik_degisimi": ["..."]}}"""

EXPECTED = {"yeniden_ifade": 2, "bicimbilimsel": 1, "kip": 1, "kisi": 1, "sayi": 1,
            "olumsuzlama": 1, "varlik_degisimi": 1}
NULLABLE = {"kip", "kisi", "sayi"}
POSITIVE = {"yeniden_ifade", "bicimbilimsel", "kip", "kisi", "ascii"}
ASCII = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")
lock = threading.Lock()
spent = [0.0]


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def clean(q):
    # TurkishMMLU metinleri kısmen ayrışık (NFD) Unicode içeriyor: önce NFC'ye birleştir.
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", q)).strip()


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def ascii_fold(q):
    return tr_lower(q).translate(ASCII)


def load_source(source):
    """(gid, soru, meta) listesi. TurkishMMLU: test kilidindeki qid'ler hariç."""
    if source == "turkishmmlu":
        data = json.loads((ROOT / "data/raw/turkishmmlu/turkishmmlu_sub.json").read_text())
        locked = set(json.loads((ROOT / "data/tr_cachebench/test_lock.json").read_text())["turkishmmlu_qids"])
        by_subj = defaultdict(list)
        for i, x in enumerate(data):
            qid = f"tmmlu-{i:04d}"
            if qid in locked:
                continue
            by_subj[x["subject"]].append((qid, clean(x["question"]),
                                          {"subject": x["subject"], "answer_text": clean(x["choices"][x["answer"]])}))
        # Konu tabakalı örnekleme: her konudan orantılı pay (tohum 0)
        rng = random.Random(0)
        total = sum(len(v) for v in by_subj.values())
        out = []
        for subj in sorted(by_subj):
            k = round(N_MMLU * len(by_subj[subj]) / total)
            out += rng.sample(by_subj[subj], min(k, len(by_subj[subj])))
        return out
    if source == "tr_mevzuat_sc":
        rows = [json.loads(l) for l in (ROOT / "calisma/raw/tr_mevzuat_sc/records.jsonl").open()]
        pool = [r for r in rows if r["bicim"] == "soru"]  # doğal soru biçimi (boşluk doldurma değil)
        pool.sort(key=lambda r: r["id"])
        sample = random.Random(0).sample(pool, N_MEVZUAT)
        return [(r["id"], clean(r["soru"]),
                 {"kaynak_id": r["kaynak_id"], "cevap": r["cevap"], "uretici_model": r["uretici_model"]})
                for r in sample]
    raise ValueError(source)


def call(q):
    body = {"model": MODEL,
            "messages": [{"role": "system", "content": SYSTEM},
                         {"role": "user", "content": TEMPLATE.format(q=q)}],
            "max_tokens": 4000, "temperature": 0.7, "thinking": False}
    d = evren_post("/chat/completions", body)
    cr = float(d.get("usage", {}).get("evren", {}).get("credits_charged_cr") or 0)
    with lock:
        spent[0] += cr
    text = d["choices"][0]["message"]["content"]
    m = re.search(r"\{.*\}", text, re.S)
    v = json.loads(m.group(0))
    out = {}
    for k, n in EXPECTED.items():
        val = v.get(k)
        if val is None and k in NULLABLE:
            out[k] = []
            continue
        if isinstance(val, str):
            val = [val]
        if not isinstance(val, list) or len([s for s in val if isinstance(s, str) and s.strip()]) < n:
            raise ValueError(f"{k} eksik")
        out[k] = [clean(s) for s in val if isinstance(s, str) and s.strip()][:n]
    return out, d.get("usage", {}), cr


def work(source, item, f, budget):
    gid, q, meta = item
    if spent[0] >= budget:
        return
    err = ""
    for attempt in range(3):  # 429'lar evren_post içinde beklenir; burada yalnızca ayrıştırma/diğer hatalar
        try:
            v, usage, cr = call(q)
            break
        except Exception as e:  # noqa: BLE001
            err = str(e)
            time.sleep(2 ** attempt)
    else:
        print(f"HATA {gid}: {err}")
        return
    variants = []
    seen = {tr_lower(q)}
    for k in EXPECTED:
        for t in v[k]:
            if tr_lower(t) in seen:  # soruyla ya da önceki varyantla aynıysa at
                continue
            seen.add(tr_lower(t))
            variants.append({"type": k, "text": t, "positive": k in POSITIVE})
    variants.append({"type": "ascii", "text": ascii_fold(q), "positive": True})
    rec = {"gid": gid, "source": source, "question": q, "meta": meta, "variants": variants,
           "gen_model": MODEL, "cr": cr, "usage": usage}
    with lock:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        f.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, choices=["turkishmmlu", "tr_mevzuat_sc"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--budget", type=float, default=1.5, help="bu çalıştırma için CR üst sınırı")
    a = ap.parse_args()
    load_env()
    out = HERE / f"varyantlar_{a.source}.jsonl"
    items = load_source(a.source)
    done = set()
    if out.exists():
        done = {json.loads(l)["gid"] for l in out.read_text().splitlines() if l.strip()}
    todo = [x for x in items if x[0] not in done][: a.limit]
    print(f"{len(done)} hazır, {len(todo)} üretilecek")
    with out.open("a") as f, ThreadPoolExecutor(min(a.workers, 6)) as ex:
        list(ex.map(lambda x: work(a.source, x, f, a.budget), todo))
    print(f"bu çalıştırmada harcanan CR: {spent[0]:.4f}")
    with (HERE / "harcama.jsonl").open("a") as h:
        h.write(json.dumps({"adim": f"uret:{a.source}", "n": len(todo), "cr": round(spent[0], 4),
                            "zaman": time.strftime("%Y-%m-%d %H:%M")}) + "\n")


if __name__ == "__main__":
    main()
