"""TR-CacheBench v0 doğrulaması: şema, grup ayrıklığı ve TEST KİLİDİ (assert ile).

Denetimler
  1. Şema: her satırda sözleşmedeki alanlar ve geçerli değerler; kimlikler tekil.
  2. Grup ayrıklığı: aynı group iki bölmede görünmez.
  3. Test kilidi: test_lock.json qid'leri train/dev'de hiçbir alanda (group, meta) geçmez;
     cache_01/pairs.jsonl'deki hiçbir metin (soru ya da varyant, normalleştirilmiş) train/dev'in
     cached/query metinlerinde bulunmaz.
  4. Bölmeler arası metin sızıntısı: train/dev metinleri test metinleriyle (normalleştirilmiş) kesişmez.
     (Bilgi amaçlı ayrıca train∩dev sayılır.)

Kullanım:  python experiments/data_01/dogrula.py   (başarısızlıkta AssertionError ile çıkar)
"""
import json
from collections import defaultdict

from ortak import OUTDIR, SPLITS, norm, lock_texts

FIELDS = {"id", "cached", "query", "label", "category", "source", "group", "split", "label_source", "teacher"}
SOURCES = {"turkishmmlu", "tr_cbs_komut", "tr_mevzuat_sc"}
LSRC = {"gold_command", "generator_intent", "human"}


def main():
    rows = {s: [json.loads(l) for l in (OUTDIR / f"{s}.jsonl").read_text().splitlines() if l.strip()]
            for s in SPLITS}
    ids = set()
    group_split = defaultdict(set)
    texts = {s: set() for s in SPLITS}
    for s, rs in rows.items():
        for p in rs:
            assert FIELDS <= set(p), f"eksik alan: {p['id']}"
            assert p["split"] == s and p["source"] in SOURCES and p["label_source"] in LSRC
            assert isinstance(p["label"], bool) and p["cached"].strip() and p["query"].strip()
            assert p["id"] not in ids, f"yinelenen id {p['id']}"
            ids.add(p["id"])
            group_split[(p["source"], p["group"])].add(s)
            texts[s].add(norm(p["cached"]))
            texts[s].add(norm(p["query"]))
    print("1. şema: tamam,", {s: len(r) for s, r in rows.items()})

    leak = [g for g, ss in group_split.items() if len(ss) > 1]
    assert not leak, f"birden çok bölmede grup: {leak[:5]}"
    print(f"2. grup ayrıklığı: tamam ({len(group_split)} grup)")

    qids, lock_txt = lock_texts()
    for s in ("train", "dev"):
        for p in rows[s]:
            blob = json.dumps({"g": p["group"], "m": p.get("meta", {}), "i": p["id"]}, ensure_ascii=False)
            hit = [q for q in qids if q in blob]
            assert not hit, f"kilitli qid {hit} {s}'de: {p['id']}"
        bad = texts[s] & lock_txt
        assert not bad, f"kilitli metin {s}'de: {list(bad)[:3]}"
    print(f"3. test kilidi: tamam ({len(qids)} kilitli qid, {len(lock_txt)} kilitli normalleştirilmiş metin; "
          f"train/dev'de 0 eşleşme)")

    tr_te = (texts["train"] | texts["dev"]) & texts["test"]
    tr_dev = texts["train"] & texts["dev"]
    assert not tr_te, f"train/dev ile test arasında ortak metin: {list(tr_te)[:3]}"
    print(f"4. bölmeler arası metin: train/dev∩test = 0; train∩dev = {len(tr_dev)}")
    print("DOĞRULAMA BAŞARILI")


if __name__ == "__main__":
    main()
