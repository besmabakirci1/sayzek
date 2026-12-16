"""Biçimbilim duyarlı çift özellikleri (doğrulayıcının "Türkçeye özgü" kısmı).

experiments/cache_02/analyze.py'deki seçici kuralın (rule_ok) alt sinyalleri AYRI özellik olarak çıkarılır;
tanımlar oradan içe aktarılır, böylece iki dosya arasında sapma olmaz. Ek olarak Snowball Türkçe kök
çıkarıcısıyla kök/ek farkı özellikleri hesaplanır.

Bütün özellikler SİMETRİKTİR: f(a, b) == f(b, a). Bu sayede eğitimde (önbellek, sorgu) sırası rastgele
değiştirilebilir (veri artırma) ve özellik tutarlı kalır.
"""
import re
import sys
import unicodedata
from functools import lru_cache
from pathlib import Path

import numpy as np
import snowballstemmer

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/cache_02"))
from analyze import (DEGIL, DOGRU, NEG_VERB, NUM, POLARITY, YANLIS, _near_copy_swap, fold,  # noqa: E402
                     rule_ok, rule_ok_kaba)

_STEM = snowballstemmer.stemmer("turkish")

FEATURE_NAMES = [
    "sayi_farki_secici",     # iki tarafta da rakam var ve çok kümeleri farklı (rule_ok'taki koşul)
    "sayi_farki_kaba",       # rakam çok kümeleri farklı (biri boş olsa da)
    "kutup_farki",           # (doğru−yanlış yönü) × olumsuzluk paritesi farklı (rule_ok'taki koşul)
    "olumsuzluk_paritesi_farki",  # NEG_VERB + "değil" sayısının paritesi farklı
    "dogru_yanlis_yonu_farki",    # sign(#doğru − #yanlış/hatalı) farklı
    "kaba_kutup_sayisi_farki",    # POLARITY kalıplarından en az birinin sayısı farklı (rule_ok_kaba)
    "neredeyse_kopya_degisim",    # uzun, neredeyse aynı metinde içerik kelimesi değişimi
    "kural_secici_ret",      # 1 − rule_ok
    "kural_kaba_ret",        # 1 − rule_ok_kaba
    "kok_jaccard",           # Snowball kök kümelerinin Jaccard benzerliği
    "yuzey_jaccard",         # katlanmış kelime kümelerinin Jaccard benzerliği
    "kok_ayni_ek_farkli",    # kökü ortak ama yüzeyi farklı kelime oranı (çekim değişimi; kip/kişi/olumsuzluk)
    "kok_simetrik_fark",     # ortak olmayan kök sayısı / toplam kök (log ölçek, 0..1'e kırpılmış)
    "uzunluk_orani",         # kısa/uzun kelime sayısı oranı
]
N_FEATURES = len(FEATURE_NAMES)


@lru_cache(maxsize=200_000)
def _stem(w):
    return _STEM.stemWord(w)


def _stemmed_words(t):
    """(katlanmış yüzey, katlanmış kök) listesi. Kök, ASCII katlamadan ÖNCE Türkçe küçük harfli metinden alınır."""
    low = t.replace("I", "ı").replace("İ", "i").lower()
    return [(fold(w), fold(_stem(w))) for w in re.findall(r"\w+", low)]


def _polarity(t):
    d = len(DOGRU.findall(t)) - len(YANLIS.findall(t))
    neg = (len(NEG_VERB.findall(t)) + len(DEGIL.findall(t))) % 2
    return int(np.sign(d)), neg


def nfc(s: str) -> str:
    """TurkishMMLU ham metni NFD (ayrışık) Unicode'da: "ğ" = g + birleşik breve. analyze.fold() yalnız birleşik
    harfleri katladığı için NFD girdide "doğru" → "dog\u0306ru" olur ve kalıplar kaçar. Her girdi önce NFC'ye çevrilir."""
    return unicodedata.normalize("NFC", s)


def pair_features(a: str, b: str) -> np.ndarray:
    """(önbellekteki, yeni) ham metinlerinden simetrik özellik vektörü (float32, N_FEATURES)."""
    a, b = nfc(a), nfc(b)
    fa, fb = fold(a), fold(b)
    na, nb = NUM.findall(fa), NUM.findall(fb)
    num_sel = bool(na and nb and sorted(na) != sorted(nb))
    num_any = sorted(na) != sorted(nb)
    pa, pb = _polarity(fa), _polarity(fb)
    eff = lambda p: (p[0] if p[0] else 1) * (-1 if p[1] else 1)  # noqa: E731  (analyze.rule_ok ile aynı)
    pol = eff(pa) != eff(pb)
    parity = pa[1] != pb[1]
    direction = pa[0] != pb[0]
    kaba_pol = any(len(p.findall(fa)) != len(p.findall(fb)) for p in POLARITY.values())
    near = _near_copy_swap(fa, fb)

    ta, tb = _stemmed_words(a), _stemmed_words(b)
    wa, wb = [w for w, _ in ta], [w for w, _ in tb]
    sa, sb = {s for _, s in ta}, {s for _, s in tb}
    jac = lambda x, y: len(x & y) / len(x | y) if (x | y) else 1.0  # noqa: E731
    # Ortak köklerden, iki tarafta farklı yüzey biçimiyle geçenlerin oranı
    by_stem_a, by_stem_b = {}, {}
    for w, st in ta:
        by_stem_a.setdefault(st, set()).add(w)
    for w, st in tb:
        by_stem_b.setdefault(st, set()).add(w)
    common = sa & sb
    infl = sum(by_stem_a[s] != by_stem_b[s] for s in common) / len(common) if common else 0.0
    symdiff = len(sa ^ sb)
    symdiff_n = min(1.0, np.log1p(symdiff) / np.log1p(max(1, len(sa | sb))))
    la, lb = len(wa), len(wb)
    ratio = min(la, lb) / max(la, lb) if max(la, lb) else 1.0
    return np.array([num_sel, num_any, pol, parity, direction, kaba_pol, near,
                     not rule_ok(a, b), not rule_ok_kaba(a, b),
                     jac(sa, sb), jac(set(wa), set(wb)), infl, symdiff_n, ratio], dtype=np.float32)


def batch_features(pairs):
    return np.stack([pair_features(a, b) for a, b in pairs]) if pairs else np.zeros((0, N_FEATURES), np.float32)


if __name__ == "__main__":
    ex = [("Aşağıda verilen ifadelerden hangisi yanlıştır?", "Aşağıda verilen ifadelerden hangisi doğrudur?"),
          ("Aşağıda verilen ifadelerden hangisi yanlıştır?", "asagida verilen ifadelerden hangisi yanlistir?"),
          ("Aşağıdakilerden hangisi doğru değildir?", "Aşağıdakilerden hangisi yanlıştır?"),
          ("2 mol su kaç gramdır?", "3 mol su kaç gramdır?")]
    for a, b in ex:
        f = pair_features(a, b)
        assert np.allclose(f, pair_features(b, a)), "özellikler simetrik değil"
        print(a, "|", b)
        print("  ", {n: round(float(v), 2) for n, v in zip(FEATURE_NAMES, f) if v})
