"""TR-CacheBench v0, adım 2: çiftlerin kurulması ve gruba göre bölme.

Kaynaklar
  tr_cbs_komut   altın JSON komutu kanonik biçime (anahtarlar sıralı JSON) çevrilir; grup = kanonik komut.
                 olumlu: aynı kanonik komutlu iki istek (yeniden_ifade, label_source=gold_command)
                 olumsuz: parametre_degisimi (aynı eylem/şekil, en az sayıda yaprak değeri farklı komut)
                          komsu_soru (Bilge en yakın komşusu olup komutu farklı olan istek)
  turkishmmlu    uret.py varyantları + komsu_soru; grup = kaynak qid (label_source=generator_intent)
  tr_mevzuat_sc  aynı yöntem; grup = kaynak soru kimliği

Sızıntı önlemi: bölme gruba göre yapılır (tohum 0, %70/%15/%15) ve TÜM olumsuz komşular yalnızca
çapanın (cached) kendi bölmesindeki metinlerden seçilir; böylece bir metin iki bölmede görünmez.
Kaynak olarak seçilmeyen havuz soruları (komşu adayları) ayrı bir tohumla (1) bölmelere atanır.

Kullanım:  python experiments/data_01/kur.py
Çıktı:     data/tr_cachebench/{train,dev,test}.jsonl
"""
import hashlib
import json
import random
from collections import Counter, defaultdict

import numpy as np

from ortak import (OUTDIR, ROOT, HERE, SPLITS, ASCII, clean, tr_lower, norm, split_groups, lock_texts, embed)

MAX_POS_PER_CMD = 2
MAX_PARAM_DIFF = 3  # parametre_degisimi en çok 3 yaprak farkı; yoksa komsu_soru
CLEF_CACHE = HERE / "clef_cache.jsonl"


def key(cached, query):
    return hashlib.sha1(f"{cached}\x1f{query}".encode()).hexdigest()


def load_clef():
    out = {}
    if CLEF_CACHE.exists():
        for line in CLEF_CACHE.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                out[r["k"]] = r["clef"]
    return out


def pair(pid, cached, query, label, category, source, group, split, label_source, meta=None):
    return {"id": pid, "cached": cached, "query": query, "label": bool(label), "category": category,
            "source": source, "group": group, "split": split, "label_source": label_source,
            "teacher": {}, "meta": meta or {}}


# ---------------------------------------------------------------- TR-CBS-Komut
def flatten(o, p=""):
    if isinstance(o, dict):
        out = {}
        for k, v in o.items():
            out.update(flatten(v, f"{p}.{k}"))
        return out
    if isinstance(o, list):
        out = {f"{p}#len": len(o)}
        for i, v in enumerate(o):
            out.update(flatten(v, f"{p}[{i}]"))
        return out
    return {p: o}


def shape(o):
    """Eylem + şekil imzası: islem/katman değerleri hariç yaprak değerleri atılmış yapı."""
    if isinstance(o, dict):
        return tuple(sorted((k, o[k] if k == "islem" else shape(v)) for k, v in o.items()))
    if isinstance(o, list):
        return ("L", tuple(shape(v) for v in o))
    return o is None


def build_cbs():
    rows = [json.loads(l) for l in (ROOT / "data/raw/tr_cbs_komut/records.jsonl").open()]
    rows.sort(key=lambda r: r["id"])
    for r in rows:
        r["obj"] = json.loads(r["altin"])
        r["canon"] = json.dumps(r["obj"], sort_keys=True, ensure_ascii=False)
        r["gid"] = "cbs-" + hashlib.sha1(r["canon"].encode()).hexdigest()[:12]
        r["text"] = clean(r["istek"])
        r["flat"] = flatten(r["obj"])
        r["shape"] = shape(r["obj"])
    split = split_groups([r["gid"] for r in rows])
    E = embed("tr_cbs_komut_istek", [r["text"] for r in rows])
    by_gid = defaultdict(list)
    for i, r in enumerate(rows):
        r["split"] = split[r["gid"]]
        by_gid[r["gid"]].append(i)
    in_split = {s: np.array([i for i, r in enumerate(rows) if r["split"] == s]) for s in SPLITS}
    by_shape = defaultdict(list)
    for i, r in enumerate(rows):
        by_shape[(r["split"], r["shape"])].append(i)

    pairs = []
    multi = sorted(g for g, ix in by_gid.items() if len(ix) > 1)
    for n_anchor, g in enumerate(multi):
        ix = by_gid[g]
        s = rows[ix[0]]["split"]
        rng = random.Random(g)
        # olumlu çiftler: farklı üretim türünden çiftlere öncelik
        cand = [(a, b) for k, a in enumerate(ix) for b in ix[k + 1:]]
        rng.shuffle(cand)
        cand.sort(key=lambda ab: rows[ab[0]]["uretim"] == rows[ab[1]]["uretim"])
        for k, (a, b) in enumerate(cand[:MAX_POS_PER_CMD]):
            if rng.random() < 0.5:
                a, b = b, a
            pairs.append(pair(f"tr_cbs_komut:{g}:yeniden_ifade:{k}", rows[a]["text"], rows[b]["text"], True,
                              "yeniden_ifade", "tr_cbs_komut", g, s, "gold_command",
                              {"cached_id": rows[a]["id"], "query_id": rows[b]["id"],
                               "uretim": [rows[a]["uretim"], rows[b]["uretim"]]}))
        # olumsuz çift: çapa başına bir tane, sırayla parametre_degisimi / komsu_soru
        a = sorted(ix, key=lambda i: (rows[i]["uretim"] != "sablon", rows[i]["id"]))[0]
        ra = rows[a]
        want = "parametre_degisimi" if n_anchor % 2 == 0 else "komsu_soru"
        best = None
        if want == "parametre_degisimi":
            cands = [j for j in by_shape[(s, ra["shape"])] if rows[j]["gid"] != g]
            if cands:
                fa = ra["flat"]
                scored = []
                for j in cands:
                    fb = rows[j]["flat"]
                    diff = [k for k in set(fa) | set(fb) if fa.get(k) != fb.get(k)]
                    scored.append((len(diff), -float(E[a] @ E[j]), j, diff))
                d, negcos, j, diff = min(scored)
                if d <= MAX_PARAM_DIFF:
                    best = (j, {"fark_sayisi": d, "farkli_alanlar": sorted(diff)[:6], "cos": round(-negcos, 4)})
            if best is None:
                want = "komsu_soru"
        if want == "komsu_soru":
            cand_ix = in_split[s]
            sims = E[cand_ix] @ E[a]
            for t in np.argsort(-sims):
                j = int(cand_ix[t])
                if rows[j]["gid"] != g:
                    best = (j, {"cos": round(float(sims[t]), 4)})
                    break
        j, meta = best
        meta.update({"cached_id": ra["id"], "query_id": rows[j]["id"], "query_group": rows[j]["gid"]})
        pairs.append(pair(f"tr_cbs_komut:{g}:{want}:0", ra["text"], rows[j]["text"], False, want,
                          "tr_cbs_komut", g, s, "gold_command", meta))
    return pairs


# ------------------------------------------------- TurkishMMLU ve TR-Mevzuat-SC
def load_pool(source):
    """Komşu adayı havuzu: (id, metin, normalleştirilmiş cevap)."""
    if source == "turkishmmlu":
        data = json.loads((ROOT / "data/raw/turkishmmlu/turkishmmlu_sub.json").read_text())
        locked = set(json.loads((OUTDIR / "test_lock.json").read_text())["turkishmmlu_qids"])
        return [(f"tmmlu-{i:04d}", clean(x["question"]), norm(x["choices"][x["answer"]]))
                for i, x in enumerate(data) if f"tmmlu-{i:04d}" not in locked]
    rows = [json.loads(l) for l in (ROOT / "calisma/raw/tr_mevzuat_sc/records.jsonl").open()]
    return sorted([(r["id"], clean(r["soru"]), norm(r["cevap"])) for r in rows if r["bicim"] == "soru"])


def build_generated(source, lock_txt, stats):
    recs = [json.loads(l) for l in (HERE / f"varyantlar_{source}.jsonl").read_text().splitlines() if l.strip()]
    recs.sort(key=lambda r: r["gid"])
    split = split_groups([r["gid"] for r in recs])
    # kilitli bir metinle çakışan kaynak soru varsa grubu teste zorla
    for r in recs:
        if norm(r["question"]) in lock_txt and split[r["gid"]] != "test":
            split[r["gid"]] = "test"
            stats[f"{source}:teste_zorlanan_grup"] += 1
    pool = load_pool(source)
    src_ids = {r["gid"] for r in recs}
    pool_split = split_groups([p[0] for p in pool if p[0] not in src_ids], seed=1)
    pool_split.update(split)
    pool = [p for p in pool if p[0] in pool_split]
    E = embed(f"{source}_havuz", [p[1] for p in pool])
    pidx = {p[0]: i for i, p in enumerate(pool)}
    pool_by_split = {s: np.array([i for i, p in enumerate(pool) if pool_split[p[0]] == s]) for s in SPLITS}

    pairs = []
    for r in recs:
        g, s = r["gid"], split[r["gid"]]
        q = clean(r["question"])
        nq = norm(q)
        for k, v in enumerate(r["variants"]):
            t = tr_lower(q).translate(ASCII) if v["type"] == "ascii" else clean(v["text"])
            if v["type"] != "ascii" and norm(t) == nq:
                stats[f"{source}:atilan_ozdes_varyant"] += 1
                continue
            if s != "test" and norm(t) in lock_txt:
                stats[f"{source}:atilan_kilitli_varyant"] += 1
                continue
            pairs.append(pair(f"{source}:{g}:{v['type']}:{k}", q, t, v["positive"], v["type"], source, g, s,
                              "generator_intent", {"gen_model": r["gen_model"]}))
        # komsu_soru: aynı bölmedeki havuzdan en yakın, metni ve cevabı farklı soru
        a = pidx[g]
        cand = pool_by_split[s]
        sims = E[cand] @ E[a]
        for t_ in np.argsort(-sims):
            j = int(cand[t_])
            pj = pool[j]
            if j == a or norm(pj[1]) == nq or pj[2] == pool[a][2]:
                continue
            if s != "test" and norm(pj[1]) in lock_txt:
                continue
            pairs.append(pair(f"{source}:{g}:komsu_soru:0", q, pj[1], False, "komsu_soru", source, g, s,
                              "generator_intent", {"query_id": pj[0], "cos": round(float(sims[t_]), 4),
                                                   "komsu_secimi": "Bilge-embedding-1B sts"}))
            break
    return pairs


def main():
    _, lock_txt = lock_texts()
    stats = Counter()
    pairs = build_cbs()
    for src in ("turkishmmlu", "tr_mevzuat_sc"):
        if (HERE / f"varyantlar_{src}.jsonl").exists():
            pairs += build_generated(src, lock_txt, stats)
    clef = load_clef()
    for p in pairs:
        c = clef.get(key(p["cached"], p["query"]))
        if c is not None:
            p["teacher"]["clef"] = c
    ids = Counter(p["id"] for p in pairs)
    assert max(ids.values()) == 1, "yinelenen çift kimliği"
    OUTDIR.mkdir(parents=True, exist_ok=True)
    for s in SPLITS:
        with (OUTDIR / f"{s}.jsonl").open("w") as f:
            for p in pairs:
                if p["split"] == s:
                    f.write(json.dumps(p, ensure_ascii=False) + "\n")
    print(dict(stats))
    print(Counter((p["source"], p["split"]) for p in pairs))


if __name__ == "__main__":
    main()
