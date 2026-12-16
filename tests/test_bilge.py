"""Bilge-embedding-1B ile gerçek gömme (yavaş; yalnızca `pytest -m bilge` ile çalışır). Ağa çıkmaz:
model HF önbelleğinden yüklenir (HF_HUB_OFFLINE)."""
import os

import numpy as np
import pytest

pytestmark = pytest.mark.bilge


async def test_bilge_gomme_ve_benzerlik():
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from sayzek.embeddings import BilgeEmbedder
    e = BilgeEmbedder()
    v = await e.aembed(["Türkiye'nin başkenti neresidir?", "Türkiye'nin başkenti hangi şehirdir?",
                        "Fotosentez hangi organelde gerçekleşir?"])
    assert v.shape[0] == 3 and v.dtype == np.float32
    assert np.allclose(np.linalg.norm(v, axis=1), 1, atol=1e-3)
    assert v[0] @ v[1] > v[0] @ v[2]


async def test_bilge_cache_01_gommeleriyle_tutarli():
    """cache_01'de kayıtlı Bilge gömmeleri (ham) ile aynı vektörler (bfloat16 toleransı)."""
    import json
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    p = root / "experiments/cache_01/emb/bilge-1b__ham.npy"
    if not p.exists():
        pytest.skip("cache_01 Bilge gömmeleri yok")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    from sayzek.embeddings import BilgeEmbedder
    recs = [json.loads(l) for l in (root / "experiments/cache_01/pairs.jsonl").read_text().splitlines() if l.strip()]
    ref = np.load(p)[:4]
    ours = await BilgeEmbedder().aembed([r["question"] for r in recs[:4]])
    assert np.min(np.sum(ref * ours, axis=1)) > 0.99
