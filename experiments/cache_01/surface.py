"""Yüzey değişimi analizi: varyantların kaynak soruya karakter düzeyi değişim oranı,
benzerlik–değişim korelasyonu ve soru bazında olumsuz/biçimbilimsel karşılaştırması.
evaluate.py raporun sonuna bu bölümü ekler; tek başına da çalışır (stdout'a yazar)."""
import difflib
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
T = ["yeniden_ifade", "bicimbilimsel", "ascii", "yakin_farkli", "olumsuzlama"]


def section(models=("qwen3-embedding-8b", "bge-m3", "e5-large", "bilge-1b")):
    recs = [json.loads(l) for l in (HERE / "pairs.jsonl").read_text().splitlines() if l.strip()]
    src, vt, d = [], [], []
    for i, r in enumerate(recs):
        for v in r["variants"]:
            src.append(i); vt.append(v["type"])
            d.append(1 - difflib.SequenceMatcher(None, r["question"].lower(), v["text"].lower(),
                                                 autojunk=False).ratio())
    src, vt, d = np.array(src), np.array(vt), np.array(d)
    L = ["", "## Yüzey değişimi analizi (ham metin)", "",
         "Değişim: kaynak soruya göre karakter düzeyinde değişim oranı (1 − difflib oranı), ortanca.", "",
         "| " + " | ".join(T) + " |", "|" + "---|" * len(T),
         "| " + " | ".join(f"{np.median(d[vt == t]):.1%}" for t in T) + " |", "",
         "Soru bazında: aynı sorunun olumsuz varyantı, biçimbilimsel (olumlu) varyantından daha benzer çıkıyorsa "
         "eşik bu ikisini o soruda ayıramaz.", "",
         "| Model | r(benzerlik, değişim) tümü / olumlu / olumsuz | olumsuzlama > biçimbilimsel | en benzer olumsuz > biçimbilimsel |",
         "|---|---|---|---|"]
    pos_m, neg_m = np.isin(vt, T[:2]), np.isin(vt, T[3:])
    for m in models:
        cp, qp = HERE / f"emb/{m}__ham.npy", HERE / f"emb/{m}__ham__q.npy"
        if not (cp.exists() and qp.exists()):
            continue
        s = (np.load(qp) * np.load(cp)[src]).sum(1)
        def mx(i, t):
            return s[(src == i) & (vt == t)].max()
        n = len(recs)
        a = sum(mx(i, "olumsuzlama") > mx(i, "bicimbilimsel") for i in range(n)) / n
        b = sum(max(mx(i, "olumsuzlama"), mx(i, "yakin_farkli")) > mx(i, "bicimbilimsel") for i in range(n)) / n
        r = lambda m_: np.corrcoef(s[m_], d[m_])[0, 1]
        L.append(f"| `{m}` | {r(np.ones_like(s, bool)):.2f} / {r(pos_m):.2f} / {r(neg_m):.2f} | {a:.0%} | {b:.0%} |")
    return L


if __name__ == "__main__":
    print("\n".join(section()))
