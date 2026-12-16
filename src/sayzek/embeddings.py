"""Gömme modelleri: yerel Bilge-embedding-1B ve EVREN qwen3-embedding-8b.

Önbellek benzerliği simetrik bir görevdir (soru ↔ soru): iki tarafa da aynı önek eklenir
(cache_01/evaluate.py ile aynı). Çıktı vektörleri L2 normalize float32'dir.

Bilge-embedding-1B: TÜBİTAK BİLGEM, bilge-community-1.0 lisansı. Built with Bilge - https://bilge.gov.tr/license
"""
import asyncio
import re
from concurrent.futures import ThreadPoolExecutor
from typing import Protocol

import numpy as np

BILGE_ID = "BILGEM-AI/Bilge-embedding-1B"
BILGE_PREFIX = "Yönerge: Anlamsal olarak benzer metni getirin\nSorgu: "  # modelin "sts" istemi
QWEN_PREFIX = "Instruct: Retrieve semantically similar text\nQuery: "
ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")


def tr_lower(s: str) -> str:
    """Türkçe küçük harf: I→ı, İ→i."""
    return s.replace("I", "ı").replace("İ", "i").lower()


def normalize(s: str, how: str = "ham") -> str:
    """cache_01'deki normalizasyonlar (kök hariç): ham | kucuk | ascii | ilk5."""
    if how == "ham":
        return s
    s = re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", tr_lower(s))).strip()
    if how == "kucuk":
        return s
    if how == "ascii":
        return s.translate(ASCII)
    if how == "ilk5":
        return " ".join(w[:5] for w in s.split())
    raise ValueError(how)


def _unit(e: np.ndarray) -> np.ndarray:
    e = np.asarray(e, dtype=np.float32)
    return e / np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-12)


class Embedder(Protocol):
    name: str  # önbellek deposuna yazılır; farklı gömücüyle yüklemeyi engeller

    async def aembed(self, texts: list[str]) -> np.ndarray: ...


class BilgeEmbedder:
    """Yerel Bilge-embedding-1B (sentence-transformers, trust_remote_code, bfloat16, MPS/CPU). Tembel yükleme.

    Model tek iş parçacıklı bir yürütücüde çalışır: olay döngüsünü bloklamaz, eşzamanlı çağrılar sıraya girer.
    """

    def __init__(self, model_id: str = BILGE_ID, norm: str = "ham", device: str | None = None, batch_size: int = 16):
        self.model_id, self.norm, self.device, self.batch_size = model_id, norm, device, batch_size
        self.name = f"bilge-1b|{norm}"
        self._model = None
        self._pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="bilge")

    def _load(self):
        if self._model is None:
            import torch
            from sentence_transformers import SentenceTransformer
            dev = self.device or ("mps" if torch.backends.mps.is_available() else "cpu")
            self._model = SentenceTransformer(self.model_id, device=dev, trust_remote_code=True,
                                              model_kwargs={"dtype": torch.bfloat16})
        return self._model

    def embed(self, texts: list[str]) -> np.ndarray:
        inp = [BILGE_PREFIX + normalize(t, self.norm) for t in texts]
        e = self._load().encode(inp, batch_size=self.batch_size, normalize_embeddings=True, convert_to_numpy=True)
        return _unit(e)

    async def aembed(self, texts: list[str]) -> np.ndarray:
        return await asyncio.get_running_loop().run_in_executor(self._pool, self.embed, texts)


class EvrenEmbedder:
    """EVREN üzerinden qwen3-embedding-8b (ağ gecikmesi ~100 ms/sorgu, cache_01)."""

    def __init__(self, client, model: str = "qwen3-embedding-8b", norm: str = "ham"):
        self.client, self.model, self.norm = client, model, norm
        self.name = f"{model}|{norm}"

    async def aembed(self, texts: list[str]) -> np.ndarray:
        inp = [QWEN_PREFIX + normalize(t, self.norm) for t in texts]
        return _unit(await self.client.embeddings(self.model, inp))
