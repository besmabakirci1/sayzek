"""Önbellek ölçütleri: experiments/cache_02/analyze.py'deki tanımların birebir taşınması.

Karar kuralı: sim >= τ (gömme benzerliği) VE doğrulayıcı puanı >= θ ise önbellekten dön.
  IO  isabet oranı       = doğru isabet / olumlu sorgu
  YIP yanlış isabet payı = yanlış isabet / tüm isabetler
Dürüst kalibrasyon: gruplar iki yarıya bölünür; (τ, θ) bir yarıda seçilir, öbüründe ölçülür, iki yön ortalanır.
"""
import numpy as np

TARGETS = [0.05, 0.01]
TAU_GRID = np.round(np.concatenate([np.arange(0.70, 0.99, 0.01), np.arange(0.99, 1.0001, 0.002)]), 3)


def io_yip(hit, label, positive):
    """Verilen isabet maskesi için (IO, YIP, isabet sayısı)."""
    hit, label, positive = (np.asarray(x, bool) for x in (hit, label, positive))
    nh, ch = int(hit.sum()), int((hit & label).sum())
    return ch / positive.sum(), (nh - ch) / nh if nh else 0.0, nh


def auc(score, label):
    """Mann-Whitney U ile ROC AUC (eşitlikler ortalama sıra)."""
    score, label = np.asarray(score, float), np.asarray(label, bool)
    if label.all() or (~label).all():
        return float("nan")
    order = score.argsort()
    ranks = np.empty(len(score))
    s_sorted = score[order]
    i = 0
    while i < len(score):
        j = i
        while j + 1 < len(score) and s_sorted[j + 1] == s_sorted[i]:
            j += 1
        ranks[order[i:j + 1]] = (i + j) / 2 + 1
        i = j + 1
    npos = label.sum()
    return float((ranks[label].sum() - npos * (npos + 1) / 2) / (npos * (~label).sum()))


def theta_grid(s):
    u = np.unique(s)
    if len(u) > 60:
        u = np.unique(np.quantile(s, np.linspace(0, 1, 61)))
    return np.concatenate([[-np.inf], u])


def operating_points(sim, s, label, positive):
    """Her (τ, θ) için (τ, θ, io, yip, isabet sayısı)."""
    out = []
    npos = positive.sum()
    for tau in TAU_GRID:
        base = sim >= tau
        for th in theta_grid(s[base]) if base.any() else [-np.inf]:
            hit = base & (s >= th)
            nh = hit.sum()
            ch = (hit & label).sum()
            out.append((tau, th, ch / npos, (nh - ch) / nh if nh else 0.0, nh))
    return out


def pick(points, target):
    ok = [p for p in points if p[3] <= target and p[4] > 0]
    return max(ok, key=lambda p: (p[2], -p[3])) if ok else None


def evaluate(sim, s, label, positive, groups, target):
    """İyimser (aynı veride) ve dürüst (çapraz) IO/YIP."""
    best = pick(operating_points(sim, s, label, positive), target)
    honest = []
    for g in (0, 1):
        cal, test = groups == g, groups != g
        p = pick(operating_points(sim[cal], s[cal], label[cal], positive[cal]), target)
        if p is None:
            honest.append((0.0, 0.0))
            continue
        tau, th = p[0], p[1]
        hit = test & (sim >= tau) & (s >= th)
        nh, ch = hit.sum(), (hit & label).sum()
        honest.append((ch / positive[test].sum(), (nh - ch) / nh if nh else 0.0))
    return best, tuple(np.mean(honest, axis=0))


def honest_decisions(sim, s, label, positive, groups, target):
    """Her satır için çapraz kalibre edilmiş karar: eşikler öbür yarıda seçilir."""
    hit = np.zeros(len(sim), bool)
    for g in (0, 1):
        cal, test = groups == g, groups != g
        p = pick(operating_points(sim[cal], s[cal], label[cal], positive[cal]), target)
        if p is not None:
            hit |= test & (sim >= p[0]) & (s >= p[1])
    return hit
