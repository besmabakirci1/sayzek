"""Eşik kalibrasyonu: bölünmüş uyumlu (split conformal) risk denetimi.

Kalibrasyon kümesinde her aday eşik için isabet kümesindeki yanlış isabet sayısı k, isabet sayısı n ise
YIP'nin tek yönlü Clopper–Pearson üst güven sınırı UCB(k, n; δ) hesaplanır. "UCB ≤ α" koşulunu sağlayan
eşikler arasından isabet oranını (IO) en büyüten seçilir.

Kontrol kolaylığı: UCB(k, n; δ) ≤ α  ⇔  P(Bin(n, α) ≤ k) ≤ δ   (binom dağılım fonksiyonu p'de azalır).

Uyarı (dürüstlük): ızgarada çok sayıda eşik denenip en iyisi seçildiğinde tek eşik için verilen (1−δ) güven
düzeyi kesin değildir. Kesin garanti için bonferroni=True (δ / denenen eşik sayısı; Learn-then-Test'in en
basit biçimi) kullanılabilir; daha tutucudur. Kalibrasyon verisi test kilidindeki (test_lock.json,
cache_01) metinleri İÇERMEMELİDİR.

Kademeli eşikler (küçük doğrulayıcı + gri bölge doğrulayıcısı):
  sim < τ                      → ıska (gömme katmanı)
  küçük ≥ θ_yüksek             → doğrudan önbellekten dön
  küçük < θ_düşük              → doğrudan ret (LLM)
  arası (gri bölge)            → clef; clef ≥ θ_gri ise dön
"""
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path

import numpy as np

from .eval.metrics import TAU_GRID, theta_grid


# ------------------------------------------------------------ Clopper–Pearson
def binom_cdf(k: int, n: int, p: float) -> float:
    """P(Bin(n, p) ≤ k), log uzayında."""
    if k >= n:
        return 1.0
    if p <= 0:
        return 1.0
    if p >= 1:
        return 0.0
    lp, lq = math.log(p), math.log1p(-p)
    lg = math.lgamma
    terms = [lg(n + 1) - lg(i + 1) - lg(n - i + 1) + i * lp + (n - i) * lq for i in range(k + 1)]
    m = max(terms)
    return min(1.0, math.exp(m) * sum(math.exp(t - m) for t in terms))


def ucb_ok(k: int, n: int, alpha: float, delta: float) -> bool:
    """Clopper–Pearson üst sınırı ≤ α mı? (n = 0 ise hayır.)"""
    if n == 0 or k / n >= alpha:  # üst sınır nokta kestiriminden küçük olamaz
        return False
    return binom_cdf(k, n, alpha) <= delta


def cp_upper(k: int, n: int, delta: float = 0.1) -> float:
    """Tek yönlü (1−δ) Clopper–Pearson üst sınırı (ikiye bölme ile)."""
    if n == 0:
        return 1.0
    if k >= n:
        return 1.0
    lo, hi = k / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if binom_cdf(k, n, mid) > delta:
            lo = mid
        else:
            hi = mid
    return hi


# ------------------------------------------------------------ eşik kümesi
@dataclass
class Thresholds:
    tau: float
    theta_high: float = math.inf    # küçük doğrulayıcı: ≥ ise dön
    theta_low: float = -math.inf    # küçük doğrulayıcı: < ise ret
    theta_gray: float = 0.5         # gri bölge doğrulayıcısı eşiği
    alpha: float = 0.05
    delta: float = 0.1
    stats: dict = field(default_factory=dict)  # kalibrasyon kümesindeki IO, YIP, UCB, gri oranı, n

    def save(self, path: Path):
        d = {k: (None if isinstance(v, float) and math.isinf(v) else v) for k, v in asdict(self).items()}
        d["_inf"] = {k: ("+" if v > 0 else "-") for k, v in asdict(self).items()
                     if isinstance(v, float) and math.isinf(v)}
        Path(path).write_text(json.dumps(d, ensure_ascii=False, indent=1))

    @classmethod
    def load(cls, path: Path) -> "Thresholds":
        d = json.loads(Path(path).read_text())
        for k, sign in d.pop("_inf", {}).items():
            d[k] = math.inf if sign == "+" else -math.inf
        return cls(**d)


def conformal_pick(sim, s, label, positive, alpha: float, delta: float = 0.1, bonferroni: bool = False):
    """Tek doğrulayıcı: UCB(YIP) ≤ α olan (τ, θ) içinden IO'yu en büyüten.
    Dönüş: dict(tau, theta, io, yip, ucb, hits) ya da None."""
    sim, s = np.asarray(sim, float), np.nan_to_num(np.asarray(s, float), nan=0.0)
    label, positive = np.asarray(label, bool), np.asarray(positive, bool)
    pts = []
    for tau in TAU_GRID:
        base = sim >= tau
        for th in theta_grid(s[base]) if base.any() else [-np.inf]:
            hit = base & (s >= th)
            pts.append((float(tau), float(th), int(hit.sum()), int((hit & label).sum())))
    d = delta / len(pts) if bonferroni else delta
    npos = positive.sum()
    best = None
    for tau, th, nh, ch in pts:
        if not ucb_ok(nh - ch, nh, alpha, d):
            continue
        key = (ch / npos, -(nh - ch) / nh)
        if best is None or key > best[0]:
            best = (key, dict(tau=tau, theta=th, io=ch / npos, yip=(nh - ch) / nh, hits=nh))
    if best is None:
        return None
    out = best[1]
    out["ucb"] = cp_upper(out["hits"] - round(out["io"] * npos), out["hits"], d)
    return out


def calibrate_cascade(sim, small, gray, label, positive, alpha: float = 0.05, beta: float = 0.05,
                      delta: float = 0.1) -> Thresholds | None:
    """Kademeli eşikler. small=None ise küçük doğrulayıcı yok: τ üstündeki her aday gri bölgeye gider.

    Her τ için:
      θ_yüksek: doğrudan dönülen kümede UCB(YIP) ≤ α olan en küçük eşik (yoksa +∞).
      θ_düşük : doğrudan reddedilen kümede kaybedilen doğru-isabet payının UCB'si ≤ β olan en büyük eşik.
      θ_gri   : toplam isabet kümesinde (doğrudan ∪ gri-onaylı) UCB(YIP) ≤ α olan, IO'yu en büyüten eşik.
    τ: toplam IO en büyük; eşitlikte gri bölgeye (pahalı doğrulayıcıya) daha az giden.
    """
    sim = np.asarray(sim, float)
    label, positive = np.asarray(label, bool), np.asarray(positive, bool)
    gray = np.nan_to_num(np.asarray(gray, float), nan=0.0)  # puanı olmayan: ret (güvenli taraf)
    has_small = small is not None
    small = np.nan_to_num(np.asarray(small, float), nan=0.0) if has_small else np.zeros(len(sim))
    npos = positive.sum()
    best = None
    for tau in TAU_GRID:
        base = sim >= tau
        if not base.any():
            continue
        th_high, th_low = math.inf, -math.inf
        if has_small:
            for th in theta_grid(small[base])[1:]:  # artan sıra: ilk uygun olan en çok isabet verir
                hit = base & (small >= th)
                if ucb_ok(int((hit & ~label).sum()), int(hit.sum()), alpha, delta):
                    th_high = float(th)
                    break
            n_true = int((base & label).sum())
            for th in theta_grid(small[base])[::-1]:  # azalan: ilk uygun olan en büyük ret eşiği
                if not np.isfinite(th):
                    continue
                lost = int((base & label & (small < th)).sum())
                if ucb_ok(lost, n_true, beta, delta):
                    th_low = float(th)
                    break
            th_low = min(th_low, th_high)
        direct = base & (small >= th_high)
        g = base & (small >= th_low) & (small < th_high)
        cands = [math.inf] + ([float(t) for t in theta_grid(gray[g])[1:]] if g.any() else [])
        for tg in cands:
            hit = direct | (g & (gray >= tg))
            nh, ch = int(hit.sum()), int((hit & label).sum())
            if not ucb_ok(nh - ch, nh, alpha, delta):
                continue
            key = (ch / npos, -g.mean())
            if best is None or key > best[0]:
                best = (key, dict(tau=float(tau), theta_high=th_high, theta_low=th_low, theta_gray=tg,
                                  nh=nh, ch=ch, gray_frac=float(g.mean()), direct=int(direct.sum())))
    if best is None:
        return None
    b = best[1]
    nh, ch = b["nh"], b["ch"]
    return Thresholds(tau=b["tau"], theta_high=b["theta_high"], theta_low=b["theta_low"], theta_gray=b["theta_gray"],
                      alpha=alpha, delta=delta,
                      stats=dict(io=ch / npos, yip=(nh - ch) / nh, ucb=cp_upper(nh - ch, nh, delta), hits=nh,
                                 gray_frac=b["gray_frac"], direct=b["direct"], n=int(len(sim)), beta=beta))
