"""EVREN Universe'ten TR-CBS-Komut ve TR-Mevzuat-SC kayıtlarını indirir.

Uç nokta: GET /datasets/{id}/records?limit=100&offset=N (platform anahtarı, X-API-Key).
/datasets/{id} (405), /files, /download, /export (404) çalışmadı; versions boş.
Liste uç noktası uzun hücreleri 600 karakterde keser (cut_cols). Kesilen kayıtlar tek tek
GET /datasets/{id}/records/{row_idx} ile tam hâliyle yeniden alınır. TR-Mevzuat-SC'de yalnızca 'baglam'
kesilmiş kayıtlar yeniden alınmaz (bağlam bu çalışmada kullanılmıyor; _cut_cols alanında işaretli kalır).
Çıktı: data/raw/tr_cbs_komut/records.jsonl; TR-Mevzuat-SC 50 MB'ı aştığı için calisma/raw/tr_mevzuat_sc/records.jsonl.
Lisans (kayıt düzeyinde 'lisans' alanı): her iki sette de CC0-1.0.
"""
from concurrent.futures import ThreadPoolExecutor
import json
import os
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://api.ssyz.org.tr/api/v1"
SETS = {
    "tr_cbs_komut": "01a172bb-7269-7231-8b60-9e08121ec8ad",
    "tr_mevzuat_sc": "01a172b9-fa53-7160-9ae5-1f6893ed4ed6",
}


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def get(url):
    req = urllib.request.Request(url, headers={"X-API-Key": os.environ["EVREN_PLATFORM_API_KEY"]})
    for i in range(5):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001
            print("yeniden dene", e, file=sys.stderr)
            time.sleep(2 * (i + 1))
    raise RuntimeError(url)


def main():
    load_env()
    for name, did in SETS.items():
        out = ROOT / ("calisma/raw" if name == "tr_mevzuat_sc" else "data/raw") / name / "records.jsonl"
        out.parent.mkdir(parents=True, exist_ok=True)
        rows, off, total = [], 0, None
        while total is None or off < total:
            d = get(f"{BASE}/datasets/{did}/records?limit=100&offset={off}")["data"]
            total = d["total"]
            for r in d["rows"]:
                c = dict(r["cells"])
                c["_cut_cols"] = r.get("cut_cols") or []
                c["_row_idx"] = r["row_idx"]
                rows.append(c)
            off += 100

        def refetch(i):
            r = get(f"{BASE}/datasets/{did}/records/{rows[i]['_row_idx']}")["data"]
            assert r["cells"]["id"] == rows[i]["id"]
            c = dict(r["cells"])
            c["_cut_cols"] = r.get("cut_cols") or []
            c["_row_idx"] = r["row_idx"]
            rows[i] = c

        need = [i for i, c in enumerate(rows) if set(c["_cut_cols"]) - {"baglam"}]
        with ThreadPoolExecutor(8) as ex:
            list(ex.map(refetch, need))
        print(name, "tam hâliyle yeniden alınan", len(need), "hâlâ kesik:",
              sum(bool(set(c["_cut_cols"]) - {"baglam"}) for c in rows))
        with out.open("w") as f:
            for c in rows:
                f.write(json.dumps(c, ensure_ascii=False) + "\n")
        print(name, len(rows), "/", total, out, out.stat().st_size)


if __name__ == "__main__":
    main()
