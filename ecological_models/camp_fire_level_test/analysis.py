"""The measures and criteria of the registered test (PREREG.md). No simulation here."""

import numpy as np
from scipy import stats

RESAMPLES, ALPHA = 10_000, 0.05
EVERY = 5_000                                     # steps per row of a long run
FLOOR, LOW = 0.25, 0.15                           # the screen's bars: helping kept, helping lost
WINDOW, RISEN_BY, LAST = 50_000, 200_000, 200_000  # steps: moving average, latest rise, the stretch judged in the controls
EDGE = 1e-9                                       # a mean that equals its bar but for rounding meets it


def ratio(a, b):
    """a / b, with x / 0 = infinity and 0 / 0 = not a number."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(b > 0, a / np.where(b > 0, b, 1), np.where(a > 0, np.inf, np.nan))


def growth(first, second, seed):
    """R = summed size of lineage 1 over summed size of lineage 2, and R in RESAMPLES resamples of the trials.

    A resample draws as many trials as there are, with replacement. Only trials with a lineage left matter, so the
    number of times each of those is drawn is taken from a multinomial over all trials (the same distribution).
    """
    first, second = np.asarray(first, float), np.asarray(second, float)
    k = len(first)
    seen = (first > 0) | (second > 0)
    a, b, m = first[seen], second[seen], int(seen.sum())
    rng = np.random.default_rng(seed)
    p = np.append(np.full(m, 1 / k), (k - m) / k)
    values = np.empty(RESAMPLES)
    for start in range(0, RESAMPLES, 200):
        counts = rng.multinomial(k, p, size=min(200, RESAMPLES - start))[:, :m]
        values[start:start + len(counts)] = ratio(counts @ a, counts @ b)
    return float(ratio(a.sum(), b.sum())), values


def lower(values, alpha=ALPHA):
    """Lower bound (95% unless alpha is given); a resample without a value counts as 0 (against "above")."""
    return float(np.quantile(np.nan_to_num(values, nan=0.0, posinf=np.inf), alpha / 2, method="lower"))


def upper(values, alpha=ALPHA):
    """Upper bound (95% unless alpha is given); a resample without a value counts as infinity (against "below")."""
    return float(np.quantile(np.nan_to_num(values, nan=np.inf, posinf=np.inf), 1 - alpha / 2, method="higher"))


def fewer(tagged, marker, censored):
    """Does the tagged lineage fix less often than the marker? "pass", "fail" or "inconclusive".

    One-sided exact binomial test of tagged out of tagged + marker fixations against one half. Passes if p < 0.05 with
    every censored trial counted as a tagged fixation and there are at least 10 marker fixations; fails if p >= 0.05
    even with every censored trial counted as a marker fixation.
    """
    worst = _p(tagged + censored, marker, "less")
    best = _p(tagged, marker + censored, "less")
    if worst < ALPHA and marker >= 10:
        return "pass", worst
    return ("fail" if best >= ALPHA else "inconclusive"), worst


def more(tagged, marker, censored):
    """Does the tagged lineage fix more often than the marker? Censored trials count as marker fixations for a pass."""
    worst = _p(tagged, marker + censored, "greater")
    best = _p(tagged + censored, marker, "greater")
    if worst < ALPHA:
        return "pass", worst
    return ("fail" if best >= ALPHA else "inconclusive"), worst


def _p(x, y, side):
    return 1.0 if x + y == 0 else float(stats.binomtest(int(x), int(x + y), 0.5, alternative=side).pvalue)


def two_sided(x, y):
    """Two-sided exact binomial p of x against y, for two kinds of fixation that should be equally frequent."""
    return 1.0 if x + y == 0 else float(stats.binomtest(int(x), int(x + y), 0.5).pvalue)


def exact_interval(x, n):
    """Clopper-Pearson 95% interval of x successes in n trials."""
    low = 0.0 if x == 0 else float(stats.beta.ppf(ALPHA / 2, x, n - x + 1))
    high = 1.0 if x == n else float(stats.beta.ppf(1 - ALPHA / 2, x + 1, n - x))
    return low, high


def moving(fuel):
    """Mean fuel over the last WINDOW steps, per row from the first full window on."""
    w = WINDOW // EVERY
    fuel = np.asarray(fuel, float)
    return np.convolve(fuel, np.ones(w) / w, mode="valid")          # entry j ends at row j + w - 1


def rises_and_holds(fuel, died_out):
    """True if the moving average is at least FLOOR at every row from step RISEN_BY to the end and predators are left."""
    if died_out or np.isnan(fuel).any():
        return False
    w = WINDOW // EVERY
    return bool((moving(fuel)[RISEN_BY // EVERY - w:] >= FLOOR - EDGE).all())


def lost(fuel, died_out):
    """True if mean fuel over the last LAST steps is at most LOW. A run in which predators die out is not counted as lost."""
    if died_out or np.isnan(fuel).any():
        return False
    return bool(np.mean(fuel[-(LAST // EVERY):]) <= LOW + EDGE)


def more_often(yes_a, n_a, yes_b, n_b):
    """One-sided Fisher exact p that a holds more often than b."""
    return float(stats.fisher_exact([[yes_a, n_a - yes_a], [yes_b, n_b - yes_b]], alternative="greater")[1])
