"""Yerel çapraz kodlayıcı doğrulayıcı: diskteki bir HF dizisi-sınıflandırma modelini yükler.

Model, experiments/verifier_01'de eğitilir (model agent'ı); burada yalnızca yükleyici ve arayüz var.
Girdi sırası (önbellekteki soru, yeni soru). num_labels == 1 ise sigmoid, değilse softmax[:, positive_label].
"""
from pathlib import Path

import numpy as np

from .base import Verifier


class LocalCrossEncoderVerifier(Verifier):
    def __init__(self, path: str | Path, max_length: int = 256, batch_size: int = 32, positive_label: int = 1,
                 device: str | None = None):
        self.path = Path(path)
        if not self.path.exists():
            raise FileNotFoundError(f"doğrulayıcı modeli yok: {self.path}")
        self.max_length, self.batch_size, self.positive_label, self.device = max_length, batch_size, positive_label, device
        self.name = f"yerel:{self.path.name}"
        self._tok = self._model = None

    def _load(self):
        if self._model is None:
            import torch
            from transformers import AutoModelForSequenceClassification, AutoTokenizer
            self.device = self.device or ("mps" if torch.backends.mps.is_available() else "cpu")
            self._tok = AutoTokenizer.from_pretrained(self.path)
            self._model = AutoModelForSequenceClassification.from_pretrained(self.path).to(self.device).eval()

    def score(self, pairs):
        import torch
        self._load()
        out = []
        for i in range(0, len(pairs), self.batch_size):
            chunk = pairs[i:i + self.batch_size]
            enc = self._tok([c for c, _ in chunk], [q for _, q in chunk], truncation=True, padding=True,
                            max_length=self.max_length, return_tensors="pt").to(self.device)
            with torch.no_grad():
                logits = self._model(**enc).logits.float()
            p = torch.sigmoid(logits[:, 0]) if logits.shape[1] == 1 else torch.softmax(logits, -1)[:, self.positive_label]
            out.append(p.cpu().numpy())
        return np.concatenate(out) if out else np.zeros(0)
