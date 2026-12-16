"""data_01 betiklerinin ortak yardımcıları (normalleştirme, bölme, Bilge gömmesi, test kilidi)."""
import json
import random
import re
import unicodedata
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUTDIR = ROOT / "data/tr_cachebench"
EMBDIR = ROOT / "calisma/raw/data_01_emb"  # büyük gömme önbelleği (git dışı)
SPLITS = ("train", "dev", "test")
ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def clean(q):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFC", q)).strip()


def tr_lower(s):
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(t):
    """Sızıntı denetimi için agresif normalleştirme: NFC, Türkçe küçük harf, ASCII katlama,
    noktalama atma, boşluk sıkıştırma. ascii varyantları da kaynağıyla aynı anahtara düşer."""
    t = tr_lower(clean(t)).translate(ASCII)
    t = unicodedata.normalize("NFKD", t)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = re.sub(r"[^\w\s]", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def split_groups(groups, seed=0, frac=(0.70, 0.15, 0.15)):
    """Grup kimliklerini sıralayıp tohumla karıştırır; ilk %70 train, sonraki %15 dev, kalan test."""
    g = sorted(set(groups))
    random.Random(seed).shuffle(g)
    n = len(g)
    a, b = round(n * frac[0]), round(n * (frac[0] + frac[1]))
    return {x: ("train" if i < a else "dev" if i < b else "test") for i, x in enumerate(g)}


def lock_texts():
    """Test kilidi: test_lock.json qid'leri + cache_01/pairs.jsonl'deki tüm metinler (normalleştirilmiş)."""
    lock = json.loads((OUTDIR / "test_lock.json").read_text())
    qids = set(lock["turkishmmlu_qids"])
    texts = set()
    for line in (ROOT / "experiments/cache_01/pairs.jsonl").read_text().splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        qids.add(r["qid"])
        texts.add(norm(r["question"]))
        texts.update(norm(v["text"]) for v in r["variants"])
    # Kilitli qid'lerin özgün TurkishMMLU metinleri de kilitlidir
    data = json.loads((ROOT / "data/raw/turkishmmlu/turkishmmlu_sub.json").read_text())
    for i, x in enumerate(data):
        if f"tmmlu-{i:04d}" in qids:
            texts.add(norm(x["question"]))
    return qids, texts


_model = None


def embed(name, texts, batch_size=16):
    """Bilge-embedding-1B (yerel, MPS, bfloat16), prompt_name='sts' her iki tarafta. Diskte önbelleklenir."""
    EMBDIR.mkdir(parents=True, exist_ok=True)
    path, meta = EMBDIR / f"{name}.npy", EMBDIR / f"{name}.json"
    if path.exists() and json.loads(meta.read_text())["texts"] == texts:
        return np.load(path).astype(np.float32)
    global _model
    import torch
    from sentence_transformers import SentenceTransformer
    if _model is None:
        dev = "mps" if torch.backends.mps.is_available() else "cpu"
        _model = SentenceTransformer("BILGEM-AI/Bilge-embedding-1B", device=dev, trust_remote_code=True,
                                     model_kwargs={"dtype": torch.bfloat16})
    e = _model.encode(texts, prompt_name="sts", batch_size=batch_size, normalize_embeddings=True,
                      convert_to_numpy=True, show_progress_bar=True).astype(np.float32)
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    np.save(path, e.astype(np.float16))
    meta.write_text(json.dumps({"texts": texts}, ensure_ascii=False))
    return e


def evren_post(path, body, timeout=240, max_attempts=40):
    """EVREN LLM ağ geçidine POST. 429 (fair_share_limit_exceeded) hata sayılmaz: gövdedeki resets_at'e
    (yoksa üstel geri çekilmeye) göre beklenip yeniden denenir. Diğer hatalarda 5 denemeye kadar üstel bekleme."""
    import os
    import time
    import urllib.error
    import urllib.request
    from datetime import datetime, timezone
    req = urllib.request.Request(
        os.environ["EVREN_LLM_BASE_URL"] + path, data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "X-API-Key": os.environ["EVREN_LLM_API_KEY"]})
    other = 0
    for attempt in range(max_attempts):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 429:
                wait = min(2 ** min(attempt, 6), 60)
                try:
                    txt = e.read().decode()
                    m = re.search(r'"resets_at"\s*:\s*"?([^",}]+)', txt)
                    if m:
                        v = m.group(1).strip()
                        ts = float(v) if re.fullmatch(r"[\d.]+", v) else \
                            datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
                        wait = max(0.5, min(120, ts - datetime.now(timezone.utc).timestamp() + 0.5))
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(wait)
                continue
            other += 1
            if other >= 5:
                raise
            time.sleep(2 ** other)
        except Exception:  # noqa: BLE001
            other += 1
            if other >= 5:
                raise
            time.sleep(2 ** other)
    raise RuntimeError("429 sınırı aşılamadı")
