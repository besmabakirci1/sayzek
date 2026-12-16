"""Ortak test yardımcıları. Hiçbir test gerçek EVREN'e çıkmaz."""
import asyncio
import hashlib

import numpy as np
import pytest

from sayzek import evren as ev
from sayzek.cache import CacheStore
from sayzek.calibration import Thresholds
from sayzek.pipeline import Pipeline
from sayzek.router import FixedRouter
from sayzek.verifiers import ClefVerifier
from sayzek.verifiers.base import Verifier

BASE = "https://evren.test/v1"


class FakeEmbedder:
    """Metin → belirlenimci birim vektör. `alias` ile iki metin aynı vektöre eşlenir (sim = 1)."""
    name = "sahte|ham"

    def __init__(self, dim=16, alias=None, near=None):
        self.dim, self.alias, self.near = dim, alias or {}, near or {}

    def _vec(self, t):
        if t in self.near:  # (hedef metin, karışım ağırlığı): hedefe yakın vektör
            base, w = self.near[t]
            v = w * self._vec(base) + (1 - w) * self._raw(t)
            return v / np.linalg.norm(v)
        return self._raw(self.alias.get(t, t))

    def _raw(self, t):
        seed = int(hashlib.sha256(t.encode()).hexdigest()[:8], 16)
        v = np.random.default_rng(seed).normal(size=self.dim)
        return v / np.linalg.norm(v)

    async def aembed(self, texts):
        return np.array([self._vec(t) for t in texts], dtype=np.float32)


class FixedVerifier(Verifier):
    """Küçük doğrulayıcı yerine: sabit ya da sorguya göre puan."""

    def __init__(self, value=0.5, by_query=None, name="kucuk"):
        self.value, self.by_query, self.name = value, by_query or {}, name

    def score(self, pairs):
        return np.array([self.by_query.get(q, self.value) for _, q in pairs])


class FakeClient:
    """EvrenClient yerine; gecikmeler ve iptal takibi denetlenebilir."""

    def __init__(self, answer="Cevap: B", clef=0.9, clef_delay=0.0, llm_delay=0.0, chunk_delay=0.0, cr=0.001):
        self.answer, self.clef, self.clef_delay = answer, clef, clef_delay
        self.llm_delay, self.chunk_delay, self.cr = llm_delay, chunk_delay, cr
        self.ledger = ev.Ledger()
        self.calls = {"chat": 0, "stream": 0, "clef": 0}
        self.stream_closed = False
        self.stream_finished = False
        self.chat_cancelled = False

    async def systemone(self, model, state, questions):
        self.calls["clef"] += 1
        await asyncio.sleep(self.clef_delay)
        self.ledger.add(model, 0.0002)
        return {"ayni_cevap": {"noul": self.clef}}

    async def chat(self, body):
        self.calls["chat"] += 1
        try:
            await asyncio.sleep(self.llm_delay)
        except asyncio.CancelledError:
            self.chat_cancelled = True
            raise
        self.ledger.add(body["model"], self.cr)
        return {"id": "x", "object": "chat.completion", "model": body["model"],
                "choices": [{"index": 0, "message": {"role": "assistant", "content": self.answer},
                             "finish_reason": "stop"}],
                "usage": {"evren": {"credits_charged_cr": str(self.cr)}}}

    async def chat_stream(self, body):
        self.calls["stream"] += 1
        try:
            await asyncio.sleep(self.llm_delay)
            words = self.answer.split(" ")
            for i, w in enumerate(words):
                await asyncio.sleep(self.chunk_delay)
                yield {"model": body["model"], "choices": [{"index": 0, "delta": {"content": w + (" " if i < len(words) - 1 else "")},
                                                            "finish_reason": None}]}
            yield {"model": body["model"], "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}
            self.ledger.add(body["model"], self.cr)
            yield {"model": body["model"], "choices": [], "usage": {"evren": {"credits_charged_cr": str(self.cr)}}}
            self.stream_finished = True
        finally:
            self.stream_closed = True

    async def models(self, refresh=False):
        return [{"id": "gemma-4-31b"}]

    async def aclose(self):
        pass


def make_pipeline(client, embedder=None, small=None, mode="seri", tau=0.9, theta_high=0.8, theta_low=0.2,
                  theta_gray=0.5, gray=True, log_path=None, rule_veto=True):
    emb = embedder or FakeEmbedder()
    return Pipeline(client=client, embedder=emb, store=CacheStore(emb.name), router=FixedRouter("gemma-4-31b"),
                    thresholds=Thresholds(tau=tau, theta_high=theta_high, theta_low=theta_low, theta_gray=theta_gray),
                    small=small, gray=ClefVerifier(client) if gray else None, mode=mode, top_k=3,
                    rule_veto=rule_veto, log_path=log_path)


def chat_body(q, system=None, model="gemma-4-31b", **kw):
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": q}]
    return {"model": model, "messages": msgs, **kw}


@pytest.fixture
def fake_client():
    return FakeClient()
