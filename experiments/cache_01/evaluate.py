"""Önbellek pilotu 01, adım 2: gömme modeli × metin normalizasyonu × eşik taraması.

Önbellek: 200 özgün soru. Sorgular: her sorunun varyantları (pairs.jsonl).
Her sorgu için önbellekteki en yakın soru (kosinüs) bulunur; benzerlik >= τ ise isabet.
  doğru isabet  : olumlu varyant VE en yakın soru kendi kaynağı
  yanlış isabet : olumsuz varyant isabet etti YA DA olumlu varyant başka soruya isabet etti
Ölçütler (her τ için):
  isabet oranı (IO)       = doğru isabet / olumlu sorgu
  yanlış isabet payı (YIP) = yanlış isabet / tüm isabetler   (önbellekten dönen cevabın yanlış olma olasılığı)
  olumsuz sızma (OS)      = isabet eden olumsuz / olumsuz sorgu

Kullanım:
  python experiments/cache_01/evaluate.py --models qwen3-embedding-8b bge-m3 e5-large bilge-1b
Çıktı: experiments/cache_01/emb/*.npy (gömme önbelleği), results.json, sonuclar.md
"""
import argparse
import json
import os
import re
import time
import unicodedata
import urllib.request
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
EMB = HERE / "emb"

# ad -> (arka uç, model kimliği, istem öneki)  — simetrik görev: iki tarafa da aynı önek
MODELS = {
    "qwen3-embedding-8b": ("evren", "qwen3-embedding-8b",
                           "Instruct: Retrieve semantically similar text\nQuery: "),
    "bilge-1b": ("local", "BILGEM-AI/Bilge-embedding-1B",
                 "Yönerge: Anlamsal olarak benzer metni getirin\nSorgu: "),
    "bge-m3": ("local", "BAAI/bge-m3", ""),
    "e5-large": ("local", "intfloat/multilingual-e5-large", "query: "),
}
NORMS = ["ham", "kucuk", "ascii", "kok", "ilk5"]
ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_stemmer = None


def load_env():
    for line in (ROOT / ".env").read_text().splitlines():
        if "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip())


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def normalize(s, how):
    global _stemmer
    if how == "ham":
        return s
    s = re.sub(r"[^\w\s]", " ", tr_lower(s))
    s = re.sub(r"\s+", " ", s).strip()
    if how == "kucuk":
        return s
    if how == "ascii":
        return s.translate(ASCII)
    if how == "ilk5":  # Can vd. 2007: kelimenin ilk 5 harfi
        return " ".join(w[:5] for w in s.split())
    if how == "kok":
        if _stemmer is None:
            import snowballstemmer
            _stemmer = snowballstemmer.stemmer("turkish")
        return " ".join(_stemmer.stemWords(s.split()))
    raise ValueError(how)


def embed_evren(model, texts, batch=64):
    out, t0 = [], time.perf_counter()
    for i in range(0, len(texts), batch):
        body = {"model": model, "input": texts[i:i + batch]}
        req = urllib.request.Request(
            os.environ["EVREN_LLM_BASE_URL"] + "/embeddings", data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json", "X-API-Key": os.environ["EVREN_LLM_API_KEY"]})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.loads(r.read())
                break
            except Exception:  # noqa: BLE001
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        out += [x["embedding"] for x in sorted(d["data"], key=lambda x: x["index"])]
    return np.array(out, dtype=np.float32), time.perf_counter() - t0


_local = {}


def embed_local(model_id, texts):
    import torch
    from sentence_transformers import SentenceTransformer
    if model_id not in _local:
        dev = "mps" if torch.backends.mps.is_available() else "cpu"
        kw = {"model_kwargs": {"dtype": torch.bfloat16}, "trust_remote_code": True} if "Bilge" in model_id else {}
        _local[model_id] = SentenceTransformer(model_id, device=dev, **kw)
    t0 = time.perf_counter()
    e = _local[model_id].encode(texts, batch_size=16, normalize_embeddings=True, convert_to_numpy=True)
    return e.astype(np.float32), time.perf_counter() - t0


def get_embeddings(name, norm, texts, tag=""):
    EMB.mkdir(exist_ok=True)
    path = EMB / f"{name}__{norm}{tag}.npy"
    meta = EMB / f"{name}__{norm}{tag}.json"
    if path.exists() and json.loads(meta.read_text())["n"] == len(texts):
        return np.load(path), json.loads(meta.read_text())["seconds"]
    backend, mid, prefix = MODELS[name]
    inp = [prefix + normalize(t, norm) for t in texts]
    e, sec = (embed_evren if backend == "evren" else embed_local)(mid, inp)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    np.save(path, e)
    meta.write_text(json.dumps({"n": len(texts), "seconds": sec}))
    return e, sec


def sweep(sims_top, top_idx, src, positive):
    rows = []
    correct_target = top_idx == src
    for tau in np.round(np.concatenate([np.arange(0.50, 0.99, 0.01), np.arange(0.990, 1.0, 0.001)]), 3):
        hit = sims_top >= tau
        ch = hit & positive & correct_target
        fh = hit & ~(positive & correct_target)
        nh = hit.sum()
        rows.append({"tau": float(tau),
                     "isabet_orani": float(ch.sum() / positive.sum()),
                     "yanlis_isabet_payi": float(fh.sum() / nh) if nh else 0.0,
                     "olumsuz_sizma": float((hit & ~positive).sum() / (~positive).sum())})
    return rows


def best_at(rows, max_fhp):
    ok = [r for r in rows if r["yanlis_isabet_payi"] <= max_fhp]
    return max(ok, key=lambda r: r["isabet_orani"]) if ok else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", default=list(MODELS))
    ap.add_argument("--norms", nargs="+", default=NORMS)
    ap.add_argument("--nfc", action="store_true",
                    help="Tüm metinleri NFC'ye çevir (TurkishMMLU kaynakları NFD). ascii varyantları NFC kaynaktan "
                         "yeniden üretilir. Çıktılar *_nfc dosyalarına yazılır.")
    a = ap.parse_args()
    nfc = (lambda t: unicodedata.normalize("NFC", t)) if a.nfc else (lambda t: t)
    sfx = "_nfc" if a.nfc else ""
    ascii_full = str.maketrans("çğıöşüÇĞİÖŞÜâîûÂÎÛ", "cgiosuCGIOSUaiuAIU")
    load_env()
    recs = [json.loads(l) for l in (HERE / "pairs.jsonl").read_text().splitlines() if l.strip()]
    cache_texts = [nfc(r["question"]) for r in recs]
    q_texts, src, pos, vtype = [], [], [], []
    for i, r in enumerate(recs):
        for v in r["variants"]:
            t = nfc(v["text"])
            if a.nfc and v["type"] == "ascii":  # NFD kaynaktan üretilen ascii varyantı birleştirici işaret taşıyordu
                t = tr_lower(cache_texts[i]).translate(ascii_full)
            q_texts.append(t); src.append(i); pos.append(v["positive"]); vtype.append(v["type"])
    src, pos, vtype = np.array(src), np.array(pos), np.array(vtype)
    print(f"önbellek {len(cache_texts)} soru, {len(q_texts)} sorgu ({pos.sum()} olumlu, {(~pos).sum()} olumsuz)")

    results = {}
    old = HERE / f"results{sfx}.json"
    if old.exists():
        results = json.loads(old.read_text())
    for name in a.models:
        for norm in a.norms:
            key = f"{name}|{norm}"
            try:
                C, _ = get_embeddings(name, norm, cache_texts, tag=sfx and "__nfc")
                Q, sec = get_embeddings(name, norm, q_texts, tag=(sfx and "__nfc") + "__q")
            except Exception as e:  # noqa: BLE001
                print(f"ATLANDI {key}: {e}")
                continue
            S = Q @ C.T
            top_idx = S.argmax(1)
            top = S[np.arange(len(S)), top_idx]
            rows = sweep(top, top_idx, src, pos)
            # Seçilen eşikte varyant türüne göre kırılım
            b5 = best_at(rows, 0.05)
            by_type = {}
            if b5:
                hit = top >= b5["tau"]
                for t in sorted(set(vtype)):
                    m = vtype == t
                    good = hit & m & (top_idx == src) if pos[m][0] else hit & m
                    by_type[t] = float(good.sum() / m.sum())
            ok50 = [r for r in rows if r["isabet_orani"] >= 0.5]
            pair_sim = (Q * C[src]).sum(1)
            medians = {t: float(np.median(pair_sim[vtype == t])) for t in sorted(set(vtype))}
            results[key] = {"model": name, "norm": norm, "sweep": rows,
                            "min_yip_io50": min(ok50, key=lambda r: r["yanlis_isabet_payi"]) if ok50 else None,
                            "medyan_benzerlik": medians,
                            "en_iyi_yip1": best_at(rows, 0.01), "en_iyi_yip5": b5,
                            "tur_kirilimi_yip5": by_type,
                            "ms_per_query": 1000 * sec / len(q_texts),
                            "top1_dogru_kaynak_olumlu": float((top_idx == src)[pos].mean())}
            r5 = b5 or {}
            print(f"{key:32s} top1={results[key]['top1_dogru_kaynak_olumlu']:.3f} "
                  f"YIP≤5%: τ={r5.get('tau')} IO={r5.get('isabet_orani', 0):.3f} "
                  f"{results[key]['ms_per_query']:.1f} ms/sorgu")
            old.write_text(json.dumps(results, ensure_ascii=False, indent=1))
    write_md(results, len(cache_texts), len(q_texts), int(pos.sum()), int((~pos).sum()), sfx)


def write_md(results, nc, nq, npos, nneg, sfx=""):
    L = ["# Önbellek pilotu 01: Türkçe anlamsal önbellek, gömme modeli × normalizasyon", "",
         f"- Önbellek: {nc} TurkishMMLU sorusu; sorgu: {nq} varyant ({npos} olumlu, {nneg} olumsuz)",
         "- IO: isabet oranı (olumlu sorgunun doğru kaynağa isabeti); YIP: yanlış isabet payı (isabetlerin yanlış olanı); "
         "OS: olumsuz varyantların isabet etme oranı", "",
         "## Özet", "",
         "Top-1 doğru: olumlu sorgunun en yakın komşusu kendi kaynağı mı. "
         "En düşük YIP: isabet oranı ≥%50 tutulurken ulaşılabilen en düşük yanlış isabet payı. "
         "YIP≤5% sütunu: bu sınırı tutturan eşik yoksa '-'.", "",
         "| Model | Norm. | Top-1 doğru | En düşük YIP (IO≥50%): τ / IO / YIP / OS | YIP≤5%: τ / IO | ms/sorgu |",
         "|---|---|---|---|---|---|"]
    for k, r in sorted(results.items(), key=lambda kv: (kv[1]["min_yip_io50"] or {}).get("yanlis_isabet_payi", 1)):
        m, b5 = r["min_yip_io50"] or {}, r["en_iyi_yip5"] or {}
        L.append(f"| `{r['model']}` | {r['norm']} | {r['top1_dogru_kaynak_olumlu']:.1%} | "
                 f"{m.get('tau', '-')} / {m.get('isabet_orani', 0):.1%} / {m.get('yanlis_isabet_payi', 0):.1%} / {m.get('olumsuz_sizma', 0):.1%} | "
                 f"{b5.get('tau', '-')} / {b5.get('isabet_orani', 0):.1%} | {r['ms_per_query']:.1f} |")
    mt = ["yeniden_ifade", "bicimbilimsel", "ascii", "yakin_farkli", "olumsuzlama"]
    L += ["", "## Kaynak soruya ortanca kosinüs benzerliği (varyant türüne göre)", "",
          "✓ isabet etmeli, ✗ etmemeli. ✗ sütunları ✓ sütunlarına yakın ya da yüksekse eşik ayıramaz.", "",
          "| Model | Norm. | yeniden_ifade ✓ | bicimbilimsel ✓ | ascii ✓ | yakin_farkli ✗ | olumsuzlama ✗ |",
          "|---|---|---|---|---|---|---|"]
    for k, r in sorted(results.items()):
        L.append(f"| `{r['model']}` | {r['norm']} | " + " | ".join(f"{r['medyan_benzerlik'].get(t, 0):.3f}" for t in mt) + " |")
    if not sfx:
        from surface import section
        L += section()
    else:
        L[0] += " (NFC düzeltilmiş)"
        L.insert(1, "\n> TurkishMMLU kaynak metinleri NFD Unicode biçimindeydi; varyantların çoğu NFC. Bu dosyada tüm "
                    "metinler NFC'ye çevrildi ve ascii varyantları yeniden üretildi. Düzeltilmemiş sonuçlar: sonuclar.md.")
    (HERE / f"sonuclar{sfx}.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
