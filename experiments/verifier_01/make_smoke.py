"""DUMAN verisi: hattın uçtan uca çalıştığını göstermek için kural tabanlı küçük çift kümesi.
Bu verideki sayılar RAPORLANMAZ.

TurkishMMLU (data/raw/turkishmmlu/turkishmmlu_sub.json) içinden test kilidinde (test_lock.json) OLMAYAN
ve cache_01'de geçmeyen 50 soru seçilir. Her soru için:
  ascii          olumlu  ASCII katlama + küçük harf
  kutup_esdeger  olumlu  "yanlıştır" → "doğru değildir" (anlam korunur)          [varsa]
  olumsuzlama    olumsuz "doğrudur" ↔ "yanlıştır"                                 [varsa]
  olumsuzlama    olumsuz "-dir/-dır ?" → "... değildir?" ya da "değildir" kaldırma [varsa]
  komsu_soru     olumsuz başka bir soru
Bölme soruya göre: 30 train / 10 dev / 10 test. teacher.clef SAHTE bir değerdir (etiket 0,9/0,1),
yalnızca damıtma kod yolunu çalıştırmak için eğitim satırlarının yarısına konur.

Kullanım:  python make_smoke.py   →  smoke/data/smoke.jsonl
"""
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import ROOT, locked_qids, locked_texts  # noqa: E402
from features import fold  # noqa: E402

ASCII = str.maketrans("çğıöşüâîûÇĞİÖŞÜ", "cgiosuaiuCGIOSU")


def variants(q):
    v = [("ascii", q.replace("I", "ı").replace("İ", "i").lower().translate(ASCII), True)]
    if re.search(r"yanlıştır\?", q):
        v.append(("kutup_esdeger", re.sub(r"yanlıştır\?", "doğru değildir?", q), True))
        v.append(("olumsuzlama", re.sub(r"yanlıştır\?", "doğrudur?", q), False))
    elif re.search(r"doğrudur\?", q):
        v.append(("olumsuzlama", re.sub(r"doğrudur\?", "yanlıştır?", q), False))
    if re.search(r"\w+ değildir\?", q):  # "biri değildir?" → "biridir?" (ünlü uyumu kabaca; duman verisi)
        v.append(("olumsuzlama", re.sub(r"(\w+) değildir\?", r"\1dir?", q), False))
    elif re.search(r"hangisidir\?", q):
        v.append(("olumsuzlama", re.sub(r"hangisidir\?", "hangisi değildir?", q), False))
    elif re.search(r"(\w+)(dır|dir|dur|dür|tır|tir|tur|tür)\?$", q):
        v.append(("olumsuzlama", re.sub(r"(\w+?)(dır|dir|dur|dür|tır|tir|tur|tür)\?$", r"\1 değildir?", q), False))
    return v


def main():
    data = json.loads((ROOT / "data/raw/turkishmmlu/turkishmmlu_sub.json").read_text())
    lock, texts = locked_qids(), locked_texts()
    pool = []
    for i, x in enumerate(data):
        qid, q = f"tmmlu-{i:04d}", unicodedata.normalize("NFC", x["question"])
        if qid in lock or fold(q) in texts:
            continue
        if len(variants(q)) >= 2 and len(q) < 600:
            pool.append((qid, q))
    rng = random.Random(7)
    pick = rng.sample(pool, 50)
    rows = []
    for k, (qid, q) in enumerate(pick):
        split = "train" if k < 30 else "dev" if k < 40 else "test"
        vs = variants(q)
        other = pick[(k + 1) % len(pick)][1]
        vs.append(("komsu_soru", other, False))
        for j, (cat, text, lab) in enumerate(vs):
            r = {"id": f"smoke-{qid}#{j}", "cached": q, "query": text, "label": lab, "category": cat,
                 "source": "turkishmmlu", "group": f"smoke-{qid}", "split": split, "label_source": "smoke_rule",
                 "teacher": {}}
            if split == "train" and j % 2 == 0:
                r["teacher"] = {"clef": 0.9 if lab else 0.1, "_not": "SAHTE (duman testi)"}
            rows.append(r)
    out = HERE / "smoke/data"
    out.mkdir(parents=True, exist_ok=True)
    (out / "smoke.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows))
    from collections import Counter
    print(len(rows), "çift", Counter((r["split"], r["label"]) for r in rows), Counter(r["category"] for r in rows))


if __name__ == "__main__":
    main()
