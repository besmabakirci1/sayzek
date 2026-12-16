"""Kalibrasyon: Clopper–Pearson üst sınırı ve uyumlu eşik seçimi."""
import math

import numpy as np
import pytest

from sayzek.calibration import (Thresholds, binom_cdf, calibrate_cascade, conformal_pick, cp_upper, ucb_ok)


def test_cp_upper_scipy_ile_ayni():
    stats = pytest.importorskip("scipy.stats")
    for k, n in [(0, 10), (1, 50), (5, 200), (30, 400)]:
        exact = stats.beta.ppf(0.9, k + 1, n - k)
        assert cp_upper(k, n, 0.1) == pytest.approx(exact, abs=1e-9)
        assert binom_cdf(k, n, 0.2) == pytest.approx(stats.binom.cdf(k, n, 0.2), abs=1e-12)


def test_ucb_kosulu_tutarli():
    for k, n in [(0, 59), (0, 22), (3, 300), (10, 300)]:
        assert ucb_ok(k, n, 0.05, 0.1) == (cp_upper(k, n, 0.1) <= 0.05)
    assert not ucb_ok(0, 0, 0.05, 0.1)


def synthetic(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    label = rng.random(n) < 0.5
    positive = label | (rng.random(n) < 0.1)
    sim = np.clip(0.85 + 0.08 * label + rng.normal(0, 0.04, n), 0, 1)
    small = np.clip(0.3 + 0.4 * label + rng.normal(0, 0.2, n), 0, 1)
    gray = np.clip(0.2 + 0.6 * label + rng.normal(0, 0.15, n), 0, 1)
    return sim, small, gray, label, positive


def test_conformal_pick_ucb_saglar():
    sim, small, gray, label, positive = synthetic()
    p = conformal_pick(sim, gray, label, positive, alpha=0.05, delta=0.1)
    assert p is not None and p["ucb"] <= 0.05 and p["io"] > 0.3
    hit = (sim >= p["tau"]) & (gray >= p["theta"])
    assert hit.sum() == p["hits"]
    pb = conformal_pick(sim, gray, label, positive, alpha=0.05, delta=0.1, bonferroni=True)
    assert pb is None or pb["io"] <= p["io"]  # Bonferroni daha tutucu


def test_kademeli_esikler():
    sim, small, gray, label, positive = synthetic()
    th = calibrate_cascade(sim, small, gray, label, positive, alpha=0.05, beta=0.05)
    assert th is not None
    assert th.theta_low <= th.theta_high
    assert th.stats["ucb"] <= 0.05
    # Kural yeniden uygulanınca istatistikler tutar
    base = sim >= th.tau
    direct = base & (small >= th.theta_high)
    g = base & (small >= th.theta_low) & (small < th.theta_high)
    hit = direct | (g & (gray >= th.theta_gray))
    assert hit.sum() == th.stats["hits"]
    # küçük doğrulayıcısız: her şey gri bölgede
    th0 = calibrate_cascade(sim, None, gray, label, positive, alpha=0.05)
    assert math.isinf(th0.theta_high) and th0.stats["gray_frac"] > 0


def test_esik_dosyasi(tmp_path):
    th = Thresholds(tau=0.9, theta_high=math.inf, theta_low=-math.inf, theta_gray=0.6, stats={"io": 0.4})
    th.save(tmp_path / "t.json")
    t2 = Thresholds.load(tmp_path / "t.json")
    assert t2 == th
