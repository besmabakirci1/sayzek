"""TR-CacheBench v0 istatistikleri ve insan kontrolü örneklemi.

Çıktı: experiments/data_01/istatistik.md (README'ye eklenen tablolar)
       experiments/data_01/insan_kontrolu.md (her kaynaktan tohum 0 ile 60 çift)
"""
import json
import random
from collections import Counter, defaultdict

import numpy as np

from ortak import OUTDIR, HERE, SPLITS

SRC = ("turkishmmlu", "tr_mevzuat_sc", "tr_cbs_komut")


def auc(y, s):
    y, s = np.asarray(y, bool), np.asarray(s, float)
    pos, neg = s[y], s[~y]
    if len(pos) == 0 or len(neg) == 0:
        return float("nan")
    order = np.argsort(np.concatenate([pos, neg]), kind="mergesort")
    ranks = np.empty(len(order))
    ranks[order] = np.arange(1, len(order) + 1)
    allv = np.concatenate([pos, neg])
    for v in np.unique(allv):  # bağlar için ortalama sıra
        m = allv == v
        ranks[m] = ranks[m].mean()
    return float((ranks[: len(pos)].sum() - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg)))


def main():
    rows = [json.loads(l) for s in SPLITS for l in (OUTDIR / f"{s}.jsonl").read_text().splitlines() if l.strip()]
    out = []
    out.append("### Kaynak × kategori × bölme (çift sayısı)\n")
    out.append("| kaynak | kategori | etiket | train | dev | test | toplam |\n|---|---|---|---:|---:|---:|---:|")
    c = Counter((r["source"], r["category"], r["label"], r["split"]) for r in rows)
    keys = sorted({(r["source"], r["category"], r["label"]) for r in rows}, key=lambda k: (SRC.index(k[0]), not k[2], k[1]))
    for src, cat, lab in keys:
        n = [c[(src, cat, lab, s)] for s in SPLITS]
        out.append(f"| {src} | {cat} | {'aynı' if lab else 'farklı'} | {n[0]} | {n[1]} | {n[2]} | {sum(n)} |")
    tot = [sum(1 for r in rows if r["split"] == s) for s in SPLITS]
    out.append(f"| **toplam** | | | {tot[0]} | {tot[1]} | {tot[2]} | {sum(tot)} |\n")

    out.append("### Etiket dengesi ve grup sayısı\n")
    out.append("| kaynak | bölme | çift | olumlu | olumlu oranı | grup |\n|---|---|---:|---:|---:|---:|")
    for src in SRC:
        for s in SPLITS:
            rs = [r for r in rows if r["source"] == src and r["split"] == s]
            if rs:
                p = sum(r["label"] for r in rs)
                out.append(f"| {src} | {s} | {len(rs)} | {p} | {p / len(rs):.2f} | {len({r['group'] for r in rs})} |")
    out.append("")

    sc = [r for r in rows if "clef" in r.get("teacher", {})]
    out.append(f"### clef öğretmeni ile etiket uyumu ({len(sc)}/{len(rows)} çift puanlı)\n")
    out.append("Uyum = (clef ≥ 0,5) == etiket. Olumlu kategorilerde ortalama clef yüksek, olumsuzlarda düşük olmalı.\n")
    out.append("| kaynak | kategori | etiket | n | ort. clef | uyum |\n|---|---|---|---:|---:|---:|")
    g = defaultdict(list)
    for r in sc:
        g[(r["source"], r["category"], r["label"])].append(r["teacher"]["clef"])
    for k in sorted(g, key=lambda k: (SRC.index(k[0]), not k[2], k[1])):
        v = np.array(g[k])
        agree = ((v >= 0.5) == k[2]).mean()
        out.append(f"| {k[0]} | {k[1]} | {'aynı' if k[2] else 'farklı'} | {len(v)} | {v.mean():.3f} | {agree:.2f} |")
    out.append("\n| kaynak | n | AUC | uyum (0,5) |\n|---|---:|---:|---:|")
    for src in (*SRC, None):
        rs = [r for r in sc if src is None or r["source"] == src]
        if rs:
            y = [r["label"] for r in rs]
            s = [r["teacher"]["clef"] for r in rs]
            ag = np.mean([(x >= 0.5) == l for x, l in zip(s, y)])
            out.append(f"| {src or '**hepsi**'} | {len(rs)} | {auc(y, s):.3f} | {ag:.2f} |")
    out.append("")

    # harcama
    cr_gen = defaultdict(float)
    for src in ("turkishmmlu", "tr_mevzuat_sc"):
        p = HERE / f"varyantlar_{src}.jsonl"
        if p.exists():
            cr_gen[src] = sum(json.loads(l)["cr"] for l in p.read_text().splitlines() if l.strip())
    cr_clef = 0.0
    if (HERE / "clef_cache.jsonl").exists():
        cr_clef = sum(json.loads(l)["cr"] for l in (HERE / "clef_cache.jsonl").read_text().splitlines() if l.strip())
    pilot = 0.0147 + 0.0063 + 0.0054  # ilk deneme (üretim istemi sonradan düzeltildi, çıktıları atıldı) + clef denemesi
    out.append("### Harcanan EVREN kredisi (CR, yanıtlardaki usage.evren.credits_charged_cr toplamı)\n")
    out.append("| kalem | CR |\n|---|---:|")
    for k, v in cr_gen.items():
        out.append(f"| üretim qwen3.8-flash-next: {k} | {v:.4f} |")
    out.append(f"| öğretmen clef (/systemone) | {cr_clef:.4f} |")
    out.append(f"| deneme istekleri | {pilot:.4f} |")
    out.append(f"| **toplam** | **{sum(cr_gen.values()) + cr_clef + pilot:.4f}** |\n")
    (HERE / "istatistik.md").write_text("\n".join(out))
    print("\n".join(out))

    # insan kontrolü
    rng = random.Random(0)
    lines = ["# TR-CacheBench v0: insan kontrolü örneklemi", "",
             "Her kaynaktan tohum 0 ile rastgele 60 çift (tüm bölmelerden). Etiket: **aynı** = önbellekteki "
             "sorunun cevabı yeni soru için AYNEN doğru. \"Karar\" sütununa `doğru` / `yanlış` / `belirsiz` yazın; "
             "yanlışsa kısa not ekleyin.", "",
             "| # | kaynak | kategori | etiket | önbellekteki | yeni | Karar |", "|---|---|---|---|---|---|---|"]
    esc = lambda t: t.replace("|", "\\|").replace("\n", " ")  # noqa: E731
    i = 0
    for src in SRC:
        rs = sorted((r for r in rows if r["source"] == src), key=lambda r: r["id"])
        for r in rng.sample(rs, min(60, len(rs))):
            i += 1
            lines.append(f"| {i} | {src} | {r['category']} | {'aynı' if r['label'] else 'farklı'} | "
                         f"{esc(r['cached'])} | {esc(r['query'])} |  |")
    (HERE / "insan_kontrolu.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
