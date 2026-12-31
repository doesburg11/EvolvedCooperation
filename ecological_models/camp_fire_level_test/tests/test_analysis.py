"""The measures and criteria."""

import math

import numpy as np
import pytest

from ecological_models.camp_fire_level_test import analysis as a


def test_ratio_with_zeros():
    assert a.ratio(6, 3) == 2 and a.ratio(1, 0) == np.inf and np.isnan(a.ratio(0, 0)) and a.ratio(0, 5) == 0


def test_growth_is_the_ratio_of_sums_and_resamples_like_drawing_trials():
    rng = np.random.default_rng(0)
    first = np.where(rng.random(3000) < 0.05, rng.integers(1, 60, 3000), 0)
    second = np.where(rng.random(3000) < 0.05, rng.integers(1, 30, 3000), 0)
    r, values = a.growth(first, second, 1)
    assert r == pytest.approx(first.sum() / second.sum()) and len(values) == a.RESAMPLES
    again = a.growth(first, second, 1)[1]
    assert np.array_equal(values, again)
    drawn = rng.integers(0, 3000, (2000, 3000))                    # the plain way: draw trials with replacement
    plain = first[drawn].sum(axis=1) / second[drawn].sum(axis=1)
    assert np.quantile(values, 0.025) == pytest.approx(np.quantile(plain, 0.025), rel=0.05)
    assert np.quantile(values, 0.975) == pytest.approx(np.quantile(plain, 0.975), rel=0.05)
    assert values.mean() == pytest.approx(plain.mean(), rel=0.02)


def test_bounds_count_undefined_resamples_against():
    values = np.array([np.nan] * 300 + [2.0] * 9700)
    assert a.lower(values) == 0 and a.upper(values) == np.inf      # 3% undefined: beyond either 2.5% tail
    values = np.array([np.nan] * 100 + [2.0] * 9900)
    assert a.lower(values) == 2 and a.upper(values) == 2
    assert a.upper(np.array([np.inf] * 300 + [0.5] * 9700)) == np.inf
    assert a.lower(np.linspace(0, 1, 10_000), 0.01) == pytest.approx(0.005, abs=1e-3)


def test_fewer_and_more_fixations():
    assert a.fewer(0, 40, 0)[0] == "pass" and a.fewer(30, 40, 0)[0] == "fail" and a.fewer(40, 30, 0)[0] == "fail"
    assert a.fewer(0, 9, 0)[0] == "inconclusive"                   # fewer than 10 marker fixations
    assert a.fewer(0, 12, 6)[0] == "inconclusive"                  # passes only if the censored trials are left out
    assert a.fewer(0, 0, 0)[0] == "fail" and a.fewer(0, 0, 0)[1] == 1
    assert a.more(400, 10, 0)[0] == "pass" and a.more(10, 10, 0)[0] == "fail" and a.more(12, 0, 6)[0] == "inconclusive"
    assert a.fewer(2, 20, 0)[1] == pytest.approx(sum(math.comb(22, i) for i in range(3)) / 2 ** 22)


def test_dilemma_counts_zero_predators_after_dying_out():
    from ecological_models.camp_fire_level_test import run_level
    rows = np.full((20, 14), np.nan)
    rows[:10, 0], rows[:10, 3] = 100.0, 0.5
    original, run_level.simulate = run_level.simulate, lambda *args: rows
    try:
        out = run_level._dilemma(("all", "own", 0))
    finally:
        run_level.simulate = original
    assert out["died out"] and out["predators"] == pytest.approx(100 * 5 / 15) and out["helpers at the end"] is None


def test_two_sided_and_exact_interval():
    assert a.two_sided(5, 5) == 1 and a.two_sided(0, 10) == pytest.approx(2 / 2 ** 10) and a.two_sided(0, 0) == 1
    low, high = a.exact_interval(0, 100)
    assert low == 0 and high == pytest.approx(1 - 0.025 ** (1 / 100))
    low, high = a.exact_interval(100, 100)
    assert high == 1 and low == pytest.approx(0.025 ** (1 / 100))
    low, high = a.exact_interval(10, 100)
    assert low == pytest.approx(0.0490, abs=2e-4) and high == pytest.approx(0.1762, abs=2e-4)


def rows(*levels):
    """Fuel per row: (rows, level) pairs."""
    return np.concatenate([np.full(n, v) for n, v in levels])


def test_rises_and_holds_at_its_boundaries():
    full = a.RISEN_BY // a.EVERY                                    # rows up to the step by which a run must have risen
    w, total = a.WINDOW // a.EVERY, 200
    assert a.rises_and_holds(rows((total, 0.3)), False)
    assert not a.rises_and_holds(rows((total, 0.3)), True)          # died out
    assert a.rises_and_holds(rows((full - w, 0.0), (total - full + w, 0.25)), False)      # risen just in time
    assert not a.rises_and_holds(rows((full - w + 1, 0.0), (total - full + w - 1, 0.25)), False)   # one row late
    assert not a.rises_and_holds(rows((150, 0.4), (w, 0.2), (total - 150 - w, 0.4)), False)       # a dip below the floor
    assert a.rises_and_holds(rows((150, 0.4), (1, 0.0), (total - 151, 0.4)), False)               # one low row is smoothed away
    broken = rows((total, 0.3))
    broken[-1] = np.nan
    assert not a.rises_and_holds(broken, False)


def test_lost_reads_the_last_stretch():
    last = a.LAST // a.EVERY
    assert a.lost(rows((160, 0.5), (last, 0.15)), False) and not a.lost(rows((160, 0.0), (last, 0.16)), False)
    assert not a.lost(rows((200, 0.0)), True)


def test_more_often():
    assert a.more_often(90, 100, 0, 100) < 1e-20 and a.more_often(5, 100, 5, 100) > 0.5
