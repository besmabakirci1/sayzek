"""Literatür taramasındaki açık erişimli makaleleri indirir.

Kullanım: python scripts/download_papers.py
Girdi:  docs/literatur/papers.json
Çıktı:  docs/literatur/makaleler/<kategori>/<yıl>_<yazar>_<başlık>.pdf
        docs/literatur/makaleler/indirme_raporu.tsv
"""
import json
import re
import time
import unicodedata
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "docs" / "literatur"
OUT = ROOT / "makaleler"
FOLDERS = {
    "routing": "01_yonlendirme_routing",
    "cascade": "02_basamakli_cagri_cascading",
    "uncertainty": "03_belirsizlik_kalibrasyon_zorluk",
    "cache": "04_anlamsal_onbellek_caching",
    "embedding": "05_gomme_embedding",
    "turkish": "06_turkce_dogal_dil_isleme",
    "agents_eval": "07_ajanlar_degerlendirme_veri",
    "optimization": "08_optimizasyon_pareto",
}


def slug(text, n):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return text[:n]


def candidates(p):
    urls = []
    if p.get("arxiv"):
        urls.append(re.sub(r"arxiv\.org/abs/", "arxiv.org/pdf/", p["arxiv"]).replace("http://", "https://"))
    if p.get("acl"):
        a = p["acl"].rstrip("/")
        urls.append(a if a.endswith(".pdf") else a + ".pdf")
    urls += p.get("pdfs") or []
    return list(dict.fromkeys(urls))


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (literature-review script)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    return data if data[:5] == b"%PDF-" else None


def main():
    papers = json.loads((ROOT / "papers.json").read_text())
    report = ["id\tdurum\tdosya\tkaynak"]
    for p in papers:
        folder = OUT / FOLDERS[p["cat"]]
        folder.mkdir(parents=True, exist_ok=True)
        last = (p["authors"] or ["Anon"])[0].split()[-1]
        name = f"{p['year']}_{slug(last, 20)}_{slug(p['title'], 70)}.pdf"
        path = folder / name
        if path.exists():
            report.append(f"{p['id']}\tvar\t{path.relative_to(ROOT)}\t-")
            continue
        status, src = "indirilemedi", "-"
        for url in candidates(p):
            try:
                data = fetch(url)
            except Exception:
                data = None
            time.sleep(3 if "arxiv.org" in url else 1)
            if data:
                path.write_bytes(data)
                status, src = "indirildi", url
                break
        print(status, name, flush=True)
        report.append(f"{p['id']}\t{status}\t{path.relative_to(ROOT) if status == 'indirildi' else name}\t{src}")
    (OUT / "indirme_raporu.tsv").write_text("\n".join(report) + "\n")


if __name__ == "__main__":
    main()
