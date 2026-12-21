"""Statistical tests and intervals used by the analysis scripts. Pure functions, no I/O."""
from __future__ import annotations

import math
from fractions import Fraction
from typing import Sequence

import numpy as np

SEED = 20261105
N_BOOT = 10_000


def binom_cdf_half(k: int, n: int) -> float:
    """P(X <= k) for X ~ Binomial(n, 0.5), exact."""
    if k < 0:
        return 0.0
    if k >= n:
        return 1.0
    return float(Fraction(sum(math.comb(n, i) for i in range(k + 1)), 2 ** n))


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value on the discordant pairs b, c."""
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * binom_cdf_half(min(b, c), n))


def paired_counts(x: Sequence[bool], y: Sequence[bool]) -> dict[str, int]:
    """2x2 counts for paired binary outcomes: both, x only (b), y only (c), neither."""
    both = sum(a and b for a, b in zip(x, y))
    b = sum(a and not bb for a, bb in zip(x, y))
    c = sum(bb and not a for a, bb in zip(x, y))
    return {"both": both, "x_only": b, "y_only": c, "neither": len(x) - both - b - c}


def wilson(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    """Wilson score 95% interval for k successes in n."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centre - half), min(1.0, centre + half))


def holm(pvalues: Sequence[float]) -> list[float]:
    """Holm-Bonferroni adjusted p-values, in the input order."""
    m = len(pvalues)
    order = sorted(range(m), key=lambda i: pvalues[i])
    adjusted = [0.0] * m
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def bootstrap_indices(n: int, n_boot: int = N_BOOT, seed: int = SEED) -> np.ndarray:
    """n_boot x n resampled row indices; one matrix per dataset, shared by
    every pair so all comparisons use the same resampled ID sets."""
    return np.random.default_rng(seed).integers(0, n, size=(n_boot, n))


def bootstrap_mean_ci(values: Sequence[float], idx: np.ndarray) -> tuple[float, float, float]:
    v = np.asarray(values, dtype=float)
    means = v[idx].mean(axis=1)
    return float(v.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired_bootstrap(x: Sequence[float], y: Sequence[float], idx: np.ndarray) -> dict[str, float]:
    """Mean difference x - y with percentile 95% CI and the two-sided
    bootstrap p = min(1, 2 * min(P*(d <= 0), P*(d >= 0)))."""
    d = np.asarray(x, dtype=float) - np.asarray(y, dtype=float)
    boot = d[idx].mean(axis=1)
    p = min(1.0, 2 * min(float((boot <= 0).mean()), float((boot >= 0).mean())))
    return {"diff": float(d.mean()), "ci_low": float(np.percentile(boot, 2.5)),
            "ci_high": float(np.percentile(boot, 97.5)), "p": p}


def cohen_kappa(x: Sequence[bool], y: Sequence[bool]) -> float:
    """Unweighted Cohen's kappa for two binary raters."""
    n = len(x)
    if n == 0:
        return float("nan")
    po = sum(a == b for a, b in zip(x, y)) / n
    px, py = sum(x) / n, sum(y) / n
    pe = px * py + (1 - px) * (1 - py)
    return float("nan") if pe == 1 else (po - pe) / (1 - pe)


def weighted_avg_ranks(x: np.ndarray, w: np.ndarray) -> np.ndarray:
    """Average ranks (ties averaged, 1-based) of x within the sample that
    repeats item i w[b, i] times, for each row b of w (B x n). Equal to
    rankdata(np.repeat(x, w[b])) mapped back to the items."""
    order = np.argsort(x, kind="mergesort")
    xs = x[order]
    starts = np.r_[0, np.flatnonzero(xs[1:] != xs[:-1]) + 1]
    ends = np.r_[starts[1:], len(xs)]
    cum = np.concatenate([np.zeros((w.shape[0], 1)), np.cumsum(w[:, order], axis=1)], axis=1)
    below, upto = cum[:, starts], cum[:, ends]
    group_rank = below + (upto - below + 1) / 2
    ranks = np.empty_like(w, dtype=float)
    ranks[:, order] = np.repeat(group_rank, ends - starts, axis=1)
    return ranks


def weighted_pearson(a: np.ndarray, b: np.ndarray, w: np.ndarray) -> np.ndarray:
    n = w.sum(axis=1)
    ma, mb = (w * a).sum(axis=1) / n, (w * b).sum(axis=1) / n
    da, db = a - ma[:, None], b - mb[:, None]
    cov = (w * da * db).sum(axis=1)
    den = np.sqrt((w * da * da).sum(axis=1) * (w * db * db).sum(axis=1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, cov / den, np.nan)


def spearman(x: Sequence[float], y: Sequence[float]) -> float:
    """Spearman's rho: Pearson correlation of average ranks."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    w = np.ones((1, len(x)))
    return float(weighted_pearson(weighted_avg_ranks(x, w), weighted_avg_ranks(y, w), w)[0])


def spearman_bootstrap(x: Sequence[float], y: Sequence[float], cluster: Sequence[int], idx: np.ndarray) -> dict[str, float]:
    """Spearman's rho with a percentile 95% CI from a paired bootstrap that
    resamples clusters (rows of idx index clusters 0..K-1; each cluster's
    (x, y) pairs travel together). Ties are re-averaged in every resample."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    cl = np.asarray(cluster)
    k = int(cl.max()) + 1
    counts = np.zeros((idx.shape[0], k))
    np.add.at(counts, (np.repeat(np.arange(idx.shape[0]), idx.shape[1]), idx.ravel()), 1)
    w = counts[:, cl]
    rho_b = weighted_pearson(weighted_avg_ranks(x, w), weighted_avg_ranks(y, w), w)
    ok = rho_b[~np.isnan(rho_b)]
    return {"rho": spearman(x, y), "ci_low": float(np.percentile(ok, 2.5)) if len(ok) else float("nan"),
            "ci_high": float(np.percentile(ok, 97.5)) if len(ok) else float("nan"), "n_boot_defined": int(len(ok))}
