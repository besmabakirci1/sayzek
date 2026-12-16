"""Doğrulayıcı arayüzü (SOZLESME.md).

score(pairs): (önbellekteki soru, yeni soru) çiftleri → P(aynı cevap) dizisi, 0..1.
ascore(pairs): hatta (pipeline) kullanılan asenkron sürüm. Yerel doğrulayıcılarda varsayılan olarak
score() bir iş parçacığında çalıştırılır; EVREN doğrulayıcıları ascore'u doğrudan uygular.
"""
import asyncio

import numpy as np


class Verifier:
    name: str = "verifier"

    def score(self, pairs: list[tuple[str, str]]) -> np.ndarray:
        raise NotImplementedError

    async def ascore(self, pairs: list[tuple[str, str]]) -> np.ndarray:
        return await asyncio.to_thread(self.score, pairs)


class RemoteVerifier(Verifier):
    """EVREN üzerinden çalışan doğrulayıcı. score() çevrimdışı toplu kullanım içindir:
    olay döngüsü dışında, istemcinin bir kopyasıyla çalışır."""

    def __init__(self, client):
        self.client = client

    async def _one(self, client, cached: str, query: str) -> float:
        raise NotImplementedError

    async def ascore(self, pairs):
        return np.array(await asyncio.gather(*(self._one(self.client, c, q) for c, q in pairs)), dtype=float)

    def score(self, pairs):
        async def run():
            async with self.client.clone() as c:
                return np.array(await asyncio.gather(*(self._one(c, a, b) for a, b in pairs)), dtype=float)
        return asyncio.run(run())
