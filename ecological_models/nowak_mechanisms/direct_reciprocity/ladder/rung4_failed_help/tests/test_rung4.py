"""Tests for rung 4 (failed help). All simulations use unregistered seeds (not 400-499)."""

from __future__ import annotations

import itertools
import math
from collections import defaultdict

import numpy as np
import pytest

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE as C,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    DEFECT as D,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
)

from ...rung3_alternating import run as rung3
from ...rung3_alternating.model import AlternatingAsyncModel, ShuffledAlternatingAsyncModel
from .. import run as rung4
from ..model import FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel
from ..theory import E_FAIL, alternating_step_table_with_failures

B, COST = 1.5, 0.5


def _cfg(arm="test", seed=9401, **extra):
    return rung4.model_config(arm, seed, steps=10) | extra


# --- reduction to rung 3 -----------------------------------------------------------------------------------


@pytest.mark.parametrize("arm", ["test", "shuffled", "p0"])
def test_zero_failure_reproduces_rung3_including_streams(arm):
    new_cls = {"test": FailedHelpAsyncModel, "p0": FailedHelpAsyncModel, "shuffled": ShuffledFailedHelpAsyncModel}
    old_cls = {"test": AlternatingAsyncModel, "p0": AlternatingAsyncModel, "shuffled": ShuffledAlternatingAsyncModel}
    new = new_cls[arm](_cfg(arm, 9402, failed_help_probability=0.0))
    old = old_cls[arm](rung3.model_config(arm, 9402, steps=10))
    for _ in range(300):
        assert new.step() == old.step()
    assert np.array_equal(new.last_action, old.last_action)
    assert repr(new.rng.bit_generator.state) == repr(old.rng.bit_generator.state)
    if arm == "shuffled":
        assert repr(new.shuffle_rng.bit_generator.state) == repr(old.shuffle_rng.bit_generator.state)


def test_config_differs_from_rung3_only_in_failure():
    for arm in rung4.ARMS:
        new, old = rung4.model_config(arm, 9403), rung3.model_config(arm, 9403)
        assert {k for k in new.keys() | old.keys() if new.get(k) != old.get(k)} == {"failed_help_probability"}
        assert new["failed_help_probability"] == 0.05
    assert rung4.SEEDS == list(range(400, 500))


def test_flip_errors_are_refused():
    with pytest.raises(ValueError):
        FailedHelpAsyncModel(_cfg(action_error_probability=0.01))


# --- the failure itself ------------------------------------------------------------------------------------


class _Pair(FailedHelpAsyncModel):
    forced_first = True

    def _sample_interaction_pairs(self):
        self.current_pairs = [(0, 1)]
        return self.current_pairs

    def _draw_first_donor(self, n_pairs):
        return np.array([self.forced_first] * n_pairs)


class _Exhausted(Exception):
    pass


class _Script:
    def __init__(self, values):
        self.values = list(values)
        self.used = 0

    def random(self, size=None):
        if self.used == len(self.values):
            raise _Exhausted
        self.used += 1
        return self.values[self.used - 1]


def _pair(si, sj, start, first, e=E_FAIL):
    m = _Pair(_cfg(n_sites=2, failed_help_probability=e))
    m.forced_first = first
    m.strategy[:] = [STRATEGY_IDS[si], STRATEGY_IDS[sj]]
    m.last_action[0, 1], m.last_action[1, 0] = start
    return m


def _enumerate(si, sj, start, first):
    """All failure-draw outcomes of one step, probability weighted (depth-first over the scripted draws)."""
    out = defaultdict(float)

    def explore(prefix):
        m = _pair(si, sj, start, first)
        m.rng = _Script([0.0 if fail else 0.99 for fail in prefix])
        acts = []
        m._after_turn = lambda a: acts.extend(a)
        try:
            payoff, rate = m._play_pair_games()
        except _Exhausted:
            explore(prefix + [True])
            explore(prefix + [False])
            return
        assert m.rng.used == len(prefix)
        w = math.prod(E_FAIL if fail else 1 - E_FAIL for fail in prefix)
        gives_i = sum(a for d, _, a in acts if d == 0)
        gives_j = sum(a for d, _, a in acts if d == 1)
        assert math.isclose(payoff[0], -COST * gives_i + B * gives_j)
        assert math.isclose(payoff[1], -COST * gives_j + B * gives_i)
        assert rate == (gives_i + gives_j) / 6
        end = (int(m.last_action[0, 1]), int(m.last_action[1, 0]))
        out[(end, round(float(payoff[0]), 9), gives_i)] += 0.5 * w

    explore([])
    return out


@pytest.mark.parametrize("si,sj", list(itertools.product(("ALLC", "ALLD", "TFT", "WSLS"), repeat=2)))
def test_pair_distributions_match_the_screen(si, sj):
    table = alternating_step_table_with_failures(si, sj)
    for start in itertools.product((C, D), (C, D)):
        expected = defaultdict(float)
        for end, w, pay, coop in table[start]:
            expected[(end, round(pay, 9), coop)] += w
        got = defaultdict(float)
        for first in (True, False):
            for k, v in _enumerate(si, sj, start, first).items():
                got[k] += v
        assert set(got) == set(expected)
        for k in expected:
            assert got[k] == pytest.approx(expected[k], abs=1e-12)


def test_failure_only_after_intended_give_and_alld_draws_nothing():
    m = _pair("ALLD", "ALLD", (C, C), True)
    m.rng = _Script([])
    payoff, rate = m._play_pair_games()  # would raise if any draw were made
    assert rate == 0.0 and m.intended_gives == 0
    m = _pair("ALLC", "ALLD", (C, C), True)
    m.rng = _Script([0.99, 0.0, 0.99])  # ALLC intends 3 gives: one draw each
    payoff, rate = m._play_pair_games()
    assert m.rng.used == 3 and m.intended_gives == 3 and m.failed_gives == 1
    assert payoff[0] == pytest.approx(-2 * COST) and payoff[1] == pytest.approx(2 * B)


def test_failure_records_a_defection():
    m = _pair("ALLC", "TFT", (C, C), True)
    m.rng = _Script([0.0] + [0.99] * 10)  # ALLC's first give fails
    acts = []
    m._after_turn = lambda a: acts.append(list(a))
    m._play_pair_games()
    assert acts[0] == [(0, 1, D)]
    assert acts[1] == [(1, 0, D)]  # TFT answers the failed give with D


def test_tft_pair_stays_in_mutual_defection_after_a_failure():
    m = _pair("TFT", "TFT", (C, C), True)
    m.rng = _Script([0.0])  # the only intended give fails; afterwards nobody intends C
    m._play_pair_games()
    assert (int(m.last_action[0, 1]), int(m.last_action[1, 0])) == (D, D)
    for first in (True, False):
        m.forced_first = first
        m.rng = _Script([])
        payoff, rate = m._play_pair_games()
        assert rate == 0.0


def test_wsls_stays_at_d_after_its_own_failed_give():
    m = _pair("WSLS", "ALLC", (C, C), True)
    m.rng = _Script([0.0] + [0.99] * 10)  # WSLS's first give fails
    acts = []
    m._after_turn = lambda a: acts.append(list(a))
    m._play_pair_games()
    assert acts[0] == [(0, 1, D)]
    assert acts[2] == [(0, 1, D)]  # record (D, C) is judged a win: stay at D


def test_e_one_executes_no_give():
    m = FailedHelpAsyncModel(_cfg(seed=9404, failed_help_probability=1.0))
    for _ in range(50):
        assert m.step()["mean_cooperation_rate"] == 0.0
    assert m.intended_gives > 0 and m.failed_gives == m.intended_gives


def test_realized_failure_rate_is_close_to_e():
    m = FailedHelpAsyncModel(_cfg(seed=9405))
    for _ in range(200):
        m.step()
    rate = m.failed_gives / m.intended_gives
    assert m.intended_gives > 50000
    assert abs(rate - E_FAIL) < 4 * math.sqrt(E_FAIL * (1 - E_FAIL) / m.intended_gives)


# --- the control -------------------------------------------------------------------------------------------


def test_control_applies_failure_once_on_both_paths():
    m = ShuffledFailedHelpAsyncModel(_cfg("shuffled", 9406))
    a, j, x = 0, 1, 2
    m.strategy[a] = STRATEGY_IDS["TFT"]
    act = np.full_like(m.last_action, C)
    m._met_snapshot = np.zeros_like(m.met)
    m._met_snapshot[a, j] = True
    # default path: intended C, failure draw 0.0 -> D, one draw
    m.rng = _Script([0.0])
    assert m._choose_action(a, j, act, m.last_payoff) == D and m.rng.used == 1 and m.default_reads == 1
    # redirected path: source x gave, intended C, draw 0.99 -> C, one draw
    m._met_snapshot[a, x] = True
    m.rng = _Script([0.99])
    assert m._choose_action(a, j, act, m.last_payoff) == C and m.rng.used == 1 and m.redirected_reads == 1
    # redirected path, source x defected: intended D, no draw
    act[x, a] = D
    m.rng = _Script([])
    assert m._choose_action(a, j, act, m.last_payoff) == D


def test_control_failures_leave_shuffle_stream_separate():
    extra = {"initial_strategy_frequencies": {"ALLD": 0, "ALLC": 0, "TFT": 1, "GTFT": 0, "WSLS": 0},
             "failed_help_probability": 0.0}
    base = FailedHelpAsyncModel(_cfg("test", 9407, **extra))
    sub = ShuffledFailedHelpAsyncModel(_cfg("shuffled", 9407, **extra))
    for _ in range(100):
        assert base.step() == sub.step()
    assert sub.redirected_reads > 0
    assert repr(base.rng.bit_generator.state) == repr(sub.rng.bit_generator.state)


# --- runner ------------------------------------------------------------------------------------------------


def test_run_arm_reports_shares_from_the_final_entry(monkeypatch):
    class Stub:
        failed_gives, intended_gives = 1, 20

        def __init__(self, cfg):
            self.history = []

        def step(self):
            last = len(self.history) == 2
            self.history.append({
                "mean_cooperation_rate": 0.60 if last else 0.0,
                "reciprocal_strategy_frequency": 0.50 if last else 0.0,
                "ALLD_frequency": 0.25 if last else 1.0,
                "TFT_frequency": 0.1 if last else 0.0,
                "GTFT_frequency": 0.3 if last else 0.0,
                "WSLS_frequency": 0.1 if last else 0.0,
            })

    monkeypatch.setitem(rung4.ARM_SETUP, "test", (Stub, rung4.ARM_SETUP["test"][1]))
    row = rung4.run_arm("test", 9408, steps=3)
    assert row["final_threshold_success"] == 1
    assert (row["final_TFT_frequency"], row["final_GTFT_frequency"], row["final_WSLS_frequency"]) == (0.1, 0.3, 0.1)
    assert row["realized_failure_rate"] == 0.05


def test_short_arm_runs_are_deterministic():
    for arm in rung4.ARMS:
        assert rung4.run_arm(arm, 9409, steps=50) == rung4.run_arm(arm, 9409, steps=50)


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung4.SEEDS):
            good = k < ok
            rows.append({"arm": arm, "seed": seed, "final_mean_cooperation_rate": 0.9 if good else 0.1,
                         "final_reciprocal_strategy_frequency": 0.9 if good else 0.1,
                         "final_ALLD_frequency": 0.0 if good else 0.9,
                         "final_TFT_frequency": 0.3 if good else 0.1, "final_GTFT_frequency": 0.3 if good else 0.0,
                         "final_WSLS_frequency": 0.3 if good else 0.0,
                         "final_threshold_success": int(good)})
    return rows


def test_verdict_boundaries():
    assert rung4.verdict(_rows(80, 20))[0] is True
    assert rung4.verdict(_rows(79, 20))[0] is False
    assert rung4.verdict(_rows(80, 21))[0] is False
    assert rung4.meets_endpoints(0.60, 0.50, 0.25) and not rung4.meets_endpoints(0.5999, 0.50, 0.25)


def test_invalid_rows_give_no_verdict():
    for mutate in (
        lambda r: r[150].update(final_ALLD_frequency=math.nan),
        lambda r: r[3].update(final_mean_cooperation_rate=1.2),
        lambda r: r[3].update(final_GTFT_frequency=0.5),  # shares no longer add up
        lambda r: r[7].update(final_threshold_success=2),
        lambda r: r[7].update(final_threshold_success=0),
        lambda r: r[7].update(final_threshold_success=1.9),
        lambda r: r[7].update(seed=400.9),
        lambda r: r.pop(),
        lambda r: r.append(dict(r[0])),
    ):
        rows = _rows(80, 20)
        mutate(rows)
        with pytest.raises(RuntimeError):
            rung4.verdict(rows)


@pytest.mark.parametrize("arm", ["test", "shuffled"])
def test_gtft_forgiveness_draw_comes_before_the_failure_draw(arm):
    cls = ShuffledFailedHelpAsyncModel if arm == "shuffled" else FailedHelpAsyncModel
    a, j, x = 0, 1, 2
    for draws, expected, used in (
        ([0.1, 0.0], D, 2),   # forgives (0.1 < 0.25), then the give fails
        ([0.1, 0.99], C, 2),  # forgives, give succeeds
        ([0.9], D, 1),        # does not forgive: intended D, no failure draw
    ):
        m = cls(_cfg(arm, 9410))
        m.strategy[a] = STRATEGY_IDS["GTFT"]
        act = np.full_like(m.last_action, C)
        if arm == "shuffled":
            m._met_snapshot = np.zeros_like(m.met)
            m._met_snapshot[a, [j, x]] = True
            act[x, a] = D  # the redirected record shows a defection
        else:
            act[j, a] = D
        m.rng = _Script(draws)
        assert m._choose_action(a, j, act, m.last_payoff) == expected
        assert m.rng.used == used
