"""Sözcüksel fark kuralı (maliyetsiz). experiments/cache_02/analyze.py'deki seçici rule_ok'un birebir taşınması.

Kural, iki sorunun aynı cevabı hak ettiğine itiraz etmezse 1, ederse 0 verir: farklı rakamlar, kutup
(olumsuzluk/doğru-yanlış yönü) değişimi, neredeyse aynı uzun metinde içerik kelimesi değişimi.
"""
import re
import unicodedata

import numpy as np

from .base import Verifier

ASCII = str.maketrans("çğıöşüâîû", "cgiosuaiu")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
NEG_VERB = re.compile(r"\b\w{2,}(?:m[iu]yor|maz|mez|mad[ıi]|med[i]|mam[ıi]s|memis|mayan|meyen|mamal[ıi]|memeli)"
                      r"(?:d[iı]r|t[iı]r|lar|ler|s[iı]n[iı]z)?\b")
DEGIL = re.compile(r"\bdegil")
DOGRU, YANLIS = re.compile(r"\bdogru"), re.compile(r"\b(?:yanlis|hatal)")


def fold(s):
    s = unicodedata.normalize("NFC", s)  # NFD girdiler (ör. TurkishMMLU) birleşik harfe çevrilir
    s = s.replace("I", "ı").replace("İ", "i").lower().translate(ASCII)
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s.,]", " ", s)).strip()


def _near_copy_swap(a, b):
    """Uzun ve neredeyse aynı metinde içerik kelimesi değişmesi: varlık/kavram değişimi."""
    pa = {w[:5] for w in a.split() if len(w) > 2}
    pb = {w[:5] for w in b.split() if len(w) > 2}
    if not pa or not pb:
        return False
    return len(pa & pb) / len(pa | pb) >= 0.85 and pa != pb and min(len(pa), len(pb)) >= 8


def rule_ok(a, b):
    """True: kural iki sorunun aynı cevabı hak ettiğine itiraz etmiyor (seçici sürüm)."""
    a, b = fold(a), fold(b)
    na, nb = NUM.findall(a), NUM.findall(b)
    if na and nb and sorted(na) != sorted(nb):  # iki tarafta da rakam var ve farklı
        return False

    # Kutup: (doğru − yanlış) yönü ile olumsuzluk sayısının paritesi
    def polarity(t):
        d = len(DOGRU.findall(t)) - len(YANLIS.findall(t))
        neg = (len(NEG_VERB.findall(t)) + len(DEGIL.findall(t))) % 2
        return (np.sign(d), neg)
    pa, pb = polarity(a), polarity(b)
    # "yanlıştır" ile "doğru değildir" eşdeğer: yön × parite çarpımı karşılaştırılır
    eff = lambda p: (p[0] if p[0] else 1) * (-1 if p[1] else 1)  # noqa: E731
    if eff(pa) != eff(pb):
        return False
    return not _near_copy_swap(a, b)


class RuleVerifier(Verifier):
    name = "kural"

    def score(self, pairs):
        return np.array([float(rule_ok(c, q)) for c, q in pairs])

    async def ascore(self, pairs):  # mikro saniyeler: iş parçacığına gerek yok
        return self.score(pairs)
