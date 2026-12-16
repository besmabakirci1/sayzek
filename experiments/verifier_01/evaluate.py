"""Eğitilmiş doğrulayıcıların değerlendirilmesi.

İki test kümesi:
  (i)  TR-CacheBench test bölmesi (data/tr_cachebench/*.jsonl, split == "test"). Satırda "sim" yoksa sim = 1
       alınır; karar yalnız doğrulayıcı eşiğiyle verilir. Olumlu sorgu = label. Dürüst kalibrasyon yarıları
       `group` alanına göre.
  (ii) cache_02 test kümesi: experiments/cache_02/run.py build_pairs() ile AYNI (cand_text, query, label)
       çiftleri. Bu küme eğitimde ASLA kullanılmaz (train.py test kilidini denetler). sim, label, positive ve
       yarılar analyze.py main() ile birebir aynı kurulur.
Ölçütler analyze.py'den içe aktarılır (auc, evaluate, honest_decisions): AUC, dürüst kalibrasyonlu YIP ≤ %5 ve
%1'de IO. Çift başına gecikme MPS'te batch=1 ve batch=32 ile ölçülür (belirteçleme + özellik çıkarımı dahil).

Kullanım:
  python evaluate.py --runs mmbert_feat mmbert_nofeat bilge_feat feat_logreg
  python evaluate.py --runs ... --data_dir smoke/data --out_dir smoke --tag DUMAN
Çıktı: <out_dir>/results.json (çalıştırma adına göre birleştirilir), <out_dir>/sonuclar.md, <out_dir>/scores/*.jsonl
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import DATA_DIR, Verifier, halves, load_split  # noqa: E402
from features import nfc  # noqa: E402
from analyze import NAMES, auc, evaluate, honest_decisions, rule_ok  # noqa: E402
from run import build_pairs  # noqa: E402

C2 = HERE.parents[0] / "cache_02"
CACHE02_TYPES = ["yeniden_ifade", "bicimbilimsel", "ascii", "yakin_farkli", "olumsuzlama"]
POS_TYPES = {"yeniden_ifade", "bicimbilimsel", "ascii", "kutup_esdeger"}


def cache02_set():
    rows = build_pairs()
    rng = np.random.default_rng(0)  # analyze.main() ile aynı
    src_group = rng.permutation(max(r["src"] for r in rows) + 1) % 2
    return {"name": "cache_02", "ids": [r["id"] for r in rows],
            "pairs": [(r["cand_text"], r["query"]) for r in rows],
            "sim": np.array([r["sim"] for r in rows]), "label": np.array([r["label"] for r in rows]),
            "positive": np.array([r["positive"] for r in rows]), "type": np.array([r["type"] for r in rows]),
            "groups": np.array([src_group[r["src"]] for r in rows])}


def trcb_set(data_dir):
    rows = load_split("test", data_dir)
    if not rows:
        return None
    lab = np.array([bool(r["label"]) for r in rows])
    return {"name": "trcb_test", "ids": [r["id"] for r in rows], "pairs": [(r["cached"], r["query"]) for r in rows],
            "sim": np.array([float(r.get("sim", 1.0)) for r in rows]), "label": lab,
            "positive": np.array([bool(r.get("positive", r["label"])) for r in rows]),
            "type": np.array([r.get("category", "?") for r in rows]),
            "groups": halves([str(r.get("group", r["id"])) for r in rows])}


def metrics(ds, s):
    sim, lab, pos, grp = ds["sim"], ds["label"], ds["positive"], ds["groups"]
    b5, h5 = evaluate(sim, s, lab, pos, grp, 0.05)
    b1, h1 = evaluate(sim, s, lab, pos, grp, 0.01)
    gray = sim >= 0.90
    hit = honest_decisions(sim, s, lab, pos, grp, 0.05)
    per = {}
    for t in sorted(set(ds["type"])):
        m = ds["type"] == t
        # olumlu türde doğru isabet oranı, olumsuz türde sızma (isabet) oranı
        per[t] = float((hit & m & lab).sum() / m.sum()) if t in POS_TYPES else float((hit & m).sum() / m.sum())
    return {"auc": auc(s, lab), "auc_gray": auc(s[gray], lab[gray]) if gray.any() else float("nan"),
            "honest5": [float(x) for x in h5], "honest1": [float(x) for x in h1],
            "best5": None if b5 is None else [float(x) for x in b5],
            "best1": None if b1 is None else [float(x) for x in b1], "per_type_honest5": per, "n": int(len(s))}


def sync():
    if torch.backends.mps.is_available():
        torch.mps.synchronize()


def latency(v, pairs):
    """Çift başına ms: batch=1 (50 ölçüm, medyan/P95) ve batch=32 (5 ölçüm, medyan / 32)."""
    for i in range(5):
        v.score(pairs[i: i + 1], batch_size=1)
    one = []
    for i in range(50):
        sync(); t0 = time.perf_counter()
        v.score(pairs[i: i + 1], batch_size=1)
        sync(); one.append(time.perf_counter() - t0)
    v.score(pairs[:32], batch_size=32)
    b32 = []
    for k in range(5):
        chunk = pairs[32 * k: 32 * (k + 1)]
        sync(); t0 = time.perf_counter()
        v.score(chunk, batch_size=32)
        sync(); b32.append((time.perf_counter() - t0) / len(chunk))
    mem = torch.mps.driver_allocated_memory() / 2**30 if torch.backends.mps.is_available() else 0.0
    return {"b1_med_ms": 1000 * float(np.median(one)), "b1_p95_ms": 1000 * float(np.percentile(one, 95)),
            "b32_per_pair_ms": 1000 * float(np.median(b32)), "mps_gb_after": round(mem, 2)}


def comparators():
    """cache_02/results.json'daki hazır doğrulayıcı satırları ve ölçülen medyan süreleri."""
    p = C2 / "results.json"
    if not p.exists():
        return {}
    res = json.loads(p.read_text())
    secs = {}
    for line in (C2 / "scores.jsonl").read_text().splitlines():
        x = json.loads(line)
        secs.setdefault(x["verifier"], []).append(x["seconds"])
    if "clef" in secs:
        secs["kural+clef"] = secs["clef"]  # birleşik satırın süresi clef çağrısıdır
    return {k: {**v, "ms": 1000 * float(np.median(secs[k])) if k in secs else 0.0, "label": NAMES.get(k, k)}
            for k, v in res.items()}


def pct(x):
    return f"{x:.1%}"


def write_md(out_dir, res, tag):
    L = [f"# verifier_01: damıtılmış Türkçe doğrulayıcı sonuçları{' — ' + tag + ' (RAPORLANMAZ)' if tag else ''}", "",
         "Ölçütler experiments/cache_02/analyze.py ile birebir aynı: IO = doğru isabet / olumlu sorgu, "
         "YIP = yanlış isabet / tüm isabetler; **dürüst** = eşikler bir yarıda seçilip öbür yarıda ölçülür "
         "(iki yön ortalaması). Karar: benzerlik ≥ τ **ve** doğrulayıcı ≥ θ.", ""]
    comp = comparators()
    for ds, title in (("cache_02", "cache_02 test kümesi (eğitimde hiç kullanılmadı)"),
                      ("trcb_test", "TR-CacheBench test bölmesi")):
        rows = [(k, r) for k, r in res.items() if ds in r.get("sets", {})]
        if not rows and not (ds == "cache_02" and comp):
            continue
        L += [f"## {title}", "",
              "| Doğrulayıcı | AUC | AUC (sim ≥ 0,90) | YIP ≤ %5: dürüst IO / YIP | YIP ≤ %1: dürüst IO / YIP | "
              "ms/çift b=1 (medyan) | ms/çift b=32 |", "|---|---|---|---|---|---|---|"]
        if ds == "cache_02":
            for k in ("sim", "kural", "clef", "laya", "reranker", "glm", "kural+clef"):
                if k in comp:
                    c = comp[k]
                    L.append(f"| {c['label']} *(cache_02/results.json)* | {c['auc']:.3f} | {c['auc_gray']:.3f} | "
                             f"{pct(c['honest5'][0])} / {pct(c['honest5'][1])} | {pct(c['honest1'][0])} / "
                             f"{pct(c['honest1'][1])} | {f"{c['ms']:.0f} (EVREN)" if c['ms'] else '~0 (yerel)'} | – |")
        for k, r in rows:
            m, lat = r["sets"][ds], r.get("latency") or {}
            b1 = f"{lat['b1_med_ms']:.1f}" if lat else "–"
            b32 = f"{lat['b32_per_pair_ms']:.2f}" if lat else "–"
            L.append(f"| {r['label']} | {m['auc']:.3f} | {m['auc_gray']:.3f} | {pct(m['honest5'][0])} / "
                     f"{pct(m['honest5'][1])} | {pct(m['honest1'][0])} / {pct(m['honest1'][1])} | {b1} | {b32} |")
        types = sorted({t for _, r in rows for t in r["sets"][ds]["per_type_honest5"]})
        if rows and types:
            L += ["", "Türe göre (dürüst YIP ≤ %5 kararı): olumlu türde (✓) doğru isabet, olumsuz türde (✗) sızma oranı.", "",
                  "| Doğrulayıcı | " + " | ".join(f"{t} {'✓' if t in POS_TYPES else '✗'}" for t in types) + " |",
                  "|---|" + "---|" * len(types)]
            for k, r in rows:
                per = r["sets"][ds]["per_type_honest5"]
                L.append(f"| {r['label']} | " + " | ".join(pct(per[t]) if t in per else "–" for t in types) + " |")
        L.append("")
    L += ["## Çalıştırma ayrıntıları", "", "| Çalıştırma | Taban | Özellik | α (damıtma) | train/dev | en iyi dev AUC | "
          "eğitim süresi | tepe MPS belleği |", "|---|---|---|---|---|---|---|---|"]
    for k, r in res.items():
        c = r.get("config") or {}
        if not c:
            continue
        L.append(f"| {k} | {c.get('base')} | {'var' if c.get('features') else 'yok'} | {c.get('distill_weight', 0)} | "
                 f"{c.get('n_train')}/{c.get('n_dev')} | {c.get('best_dev_auc', float('nan')):.3f} | "
                 f"{c.get('train_seconds', 0) / 60:.1f} dk | {c.get('peak_mps_gb', '–')} GB |")
    L += ["", "Not: `Sözcüksel kural (NFC)` satırı analyze.py'deki seçici kuralın girdileri Unicode NFC'ye çevrilerek "
          "hesaplanmış hâlidir. TurkishMMLU ham metni NFD olduğu için cache_02/results.json'daki `kural` satırında "
          "bazı kalıplar kaçıyor (bkz. README)."]
    (out_dir / "sonuclar.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", nargs="*", default=[], help="out/<run> adları ya da klasör yolları")
    ap.add_argument("--out_root", default=str(HERE / "out"))
    ap.add_argument("--data_dir", default=str(DATA_DIR))
    ap.add_argument("--out_dir", default=str(HERE))
    ap.add_argument("--tag", default="", help="ör. DUMAN: sonuç dosyasının başlığına eklenir")
    ap.add_argument("--no_latency", action="store_true")
    ap.add_argument("--skip_cache02", action="store_true")
    ap.add_argument("--md_only", action="store_true", help="model yüklemeden yalnız results.json'dan sonuclar.md üret")
    a = ap.parse_args()
    out_dir = Path(a.out_dir)
    (out_dir / "scores").mkdir(parents=True, exist_ok=True)
    rp = out_dir / "results.json"
    res = json.loads(rp.read_text()) if rp.exists() else {}
    if a.md_only:
        write_md(out_dir, res, a.tag)
        return

    sets = [s for s in ([] if a.skip_cache02 else [cache02_set()]) + [trcb_set(a.data_dir)] if s is not None]
    print("kümeler:", {s["name"]: len(s["pairs"]) for s in sets})

    # Eğitim gerektirmeyen taban çizgisi: seçici kural, NFC girdiyle
    res["kural_nfc"] = {"label": "Sözcüksel kural, seçici (NFC)", "sets": {}, "latency": None, "config": None}
    for ds in sets:
        s = np.array([float(rule_ok(nfc(x), nfc(y))) for x, y in ds["pairs"]])
        res["kural_nfc"]["sets"][ds["name"]] = metrics(ds, s)

    for run in a.runs:
        rd = Path(run) if Path(run).is_dir() else Path(a.out_root) / run
        t0 = time.time()
        v = Verifier(rd)
        cfg = v.cfg
        label = f"{cfg['run']} ({cfg['base']}, özellik {'var' if cfg['features'] else 'yok'}, α={cfg.get('distill_weight', 0)})"
        entry = {"label": label, "sets": {}, "config": cfg}
        for ds in sets:
            s = v.score(ds["pairs"])
            (out_dir / "scores" / f"{cfg['run']}__{ds['name']}.jsonl").write_text(
                "".join(json.dumps({"id": i, "score": float(x)}) + "\n" for i, x in zip(ds["ids"], s)))
            entry["sets"][ds["name"]] = metrics(ds, s)
            m = entry["sets"][ds["name"]]
            print(f"[{cfg['run']}] {ds['name']}: AUC {m['auc']:.3f}  dürüst5 IO {m['honest5'][0]:.1%} YIP {m['honest5'][1]:.1%}")
        lat_pairs = sets[0]["pairs"]
        entry["latency"] = None if a.no_latency or v.model is None or len(lat_pairs) < 160 else latency(v, lat_pairs)
        if v.model is None and not a.no_latency:  # yalnız özellik: CPU, belirteçleme yok
            t1 = time.perf_counter(); [v.score([p]) for p in lat_pairs[:200]]
            entry["latency"] = {"b1_med_ms": 1000 * (time.perf_counter() - t1) / 200, "b1_p95_ms": None,
                                "b32_per_pair_ms": None, "mps_gb_after": 0.0}
            t1 = time.perf_counter(); v.score(lat_pairs[:320])
            entry["latency"]["b32_per_pair_ms"] = 1000 * (time.perf_counter() - t1) / 320
        if entry["latency"]:
            print(f"[{cfg['run']}] gecikme: {entry['latency']}")
        entry["eval_seconds"] = round(time.time() - t0, 1)
        res[cfg["run"]] = entry
        del v
        if torch.backends.mps.is_available():
            torch.mps.empty_cache()
    rp.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float))
    write_md(out_dir, res, a.tag)
    print("yazıldı:", rp, out_dir / "sonuclar.md")


if __name__ == "__main__":
    main()
