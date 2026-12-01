"""Tests for rung 3 (alternating acts). All simulations use unregistered seeds (not 300-399)."""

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

from .. import run as rung3
from ..model import NO_RECORD, AlternatingAsyncModel, ShuffledAlternatingAsyncModel
from ..theory import alternating_step_table

B, COST = 1.5, 0.5


def _cfg(seed=9301, **extra):
    cfg = rung3.model_config("test", seed, steps=10)
    cfg.update(extra)
    return cfg


class _Pair(AlternatingAsyncModel):
    """Two individuals, one fixed pair, forced coin, scripted main-stream draws."""

    forced_first: bool = True

    def _sample_interaction_pairs(self):
        self.current_pairs = [(0, 1)]
        return self.current_pairs

    def _draw_first_donor(self, n_pairs):
        return np.array([self.forced_first] * n_pairs)


class _Script:
    def __init__(self, values):
        self.values = list(values)

    def random(self, size=None):
        return self.values.pop(0)


def _pair_model(si, sj, start, first, **extra):
    m = _Pair(_cfg(n_sites=2, **extra))
    m.forced_first = first
    m.strategy[:] = [STRATEGY_IDS[si], STRATEGY_IDS[sj]]
    m.last_action[0, 1], m.last_action[1, 0] = start
    return m


# --- the pair game against the theory enumeration ---------------------------------------------------------


@pytest.mark.parametrize("si,sj", list(itertools.product(("ALLC", "ALLD", "TFT", "WSLS"), repeat=2)))
def test_deterministic_pairs_match_theory_enumeration(si, sj):
    table = alternating_step_table(si, sj)
    for start in itertools.product((C, D), (C, D)):
        expected = defaultdict(float)
        for end, w, pay, coop in table[start]:
            expected[(end, round(pay, 9), coop)] += w
        got = defaultdict(float)
        for first in (True, False):
            m = _pair_model(si, sj, start, first)
            acts = []
            m._after_turn = lambda a, acts=acts: acts.extend(a)
            payoff, rate = m._play_pair_games()
            end = (int(m.last_action[0, 1]), int(m.last_action[1, 0]))
            gives_i = sum(act for donor, _, act in acts if donor == 0)
            gives_j = sum(act for donor, _, act in acts if donor == 1)
            got[(end, round(payoff[0], 9), gives_i)] += 0.5
            # accounting: payoffs are -c per own give and +b per receipt; rate = gives / 6 donor acts
            assert math.isclose(payoff[0], -COST * gives_i + B * gives_j)
            assert math.isclose(payoff[1], -COST * gives_j + B * gives_i)
            assert rate == (gives_i + gives_j) / 6
        assert dict(got) == pytest.approx(dict(expected))


def test_wsls_four_cases():
    # WSLS donates first; the partner is ALLC, so only WSLS's first decision is from the start record.
    for start, first_act in (((C, C), C), ((D, C), D), ((C, D), D), ((D, D), C)):
        m = _pair_model("WSLS", "ALLC", start, True)
        acts = []
        m._after_turn = lambda a, acts=acts: acts.extend(a)
        m._play_pair_games()
        assert acts[0] == (0, 1, first_act)


def test_alld_vs_fresh_tft_payoff_by_coin():
    for first, expected in ((True, 0.0), (False, 1.5)):  # ALLD first: TFT never gives
        m = _pair_model("ALLD", "TFT", (C, C), first)
        payoff, _ = m._play_pair_games()
        assert payoff[0] == expected


def test_gtft_forgiveness_with_scripted_draws():
    m = _pair_model("GTFT", "ALLD", (C, C), True)
    m.rng = _Script([0.1, 0.9])  # turn 3: forgive (0.1 < 0.25); turn 5: do not
    payoff, rate = m._play_pair_games()
    assert m.rng.values == []
    assert payoff[0] == pytest.approx(-2 * COST) and payoff[1] == pytest.approx(2 * B)
    assert rate == pytest.approx(2 / 6)
    assert (int(m.last_action[0, 1]), int(m.last_action[1, 0])) == (D, D)


def test_only_the_donor_record_changes_and_acts_are_visible_next_turn():
    m = _pair_model("TFT", "ALLD", (C, C), True)
    snaps = []
    m._before_turn = lambda: snaps.append(m.last_action.copy())
    acts = []
    m._after_turn = lambda a: acts.append(list(a))
    m._play_pair_games()
    assert [a[0] for a in acts] == [(0, 1, C), (1, 0, D), (0, 1, D), (1, 0, D), (0, 1, D), (1, 0, D)]
    for t in range(1, 6):
        changed = np.argwhere(snaps[t] != snaps[t - 1])
        donor, recipient, _ = acts[t - 1][0]
        assert all((r, c) == (donor, recipient) for r, c in changed)


def test_records_carry_across_steps_with_coin_kept_or_reversed():
    for second_first in (True, False):
        m = _pair_model("TFT", "ALLD", (C, C), True)
        m._play_pair_games()
        m.forced_first = second_first
        payoff, rate = m._play_pair_games()
        assert payoff[0] == 0.0 and rate == 0.0  # TFT remembers the D across the step boundary


def test_return_to_former_partner_recovers_records():
    m = AlternatingAsyncModel(_cfg(n_sites=4, partner_persistence_probability=0.0))
    m.strategy[:] = STRATEGY_IDS["TFT"]
    schedule = iter([[(0, 1), (2, 3)], [(0, 2), (1, 3)], [(0, 1), (2, 3)]])
    m._sample_interaction_pairs = lambda: next(schedule)
    m.last_action[1, 0] = D  # 1 defected toward 0 before
    m._play_pair_games()  # 0 meets 1: 0 defects back in its turns
    record = m.last_action[[0, 1], [1, 0]].copy()
    m._play_pair_games()  # 0 meets 2 instead
    assert np.array_equal(m.last_action[[0, 1], [1, 0]], record)
    assert record[1] == D or record[0] == D
    acts = []
    m._draw_first_donor = lambda n: np.array([True] * n)  # 0 donates first at the reunion
    m._after_turn = lambda a: acts.append(list(a))
    m._play_pair_games()  # 0 meets 1 again
    first = next(act for donor, recipient, act in acts[0] if (donor, recipient) == (0, 1))
    assert first == (C if record[1] == C else D)  # TFT reads 1's retained last act toward 0


def test_reciprocators_from_default_records_earn_three():
    cfg = _cfg(9302, initial_strategy_frequencies={"ALLD": 0, "ALLC": 0, "TFT": 0.3, "GTFT": 0.4, "WSLS": 0.3})
    m = AlternatingAsyncModel(cfg)
    payoff, rate = m._play_pair_games()
    assert np.allclose(payoff, 3 * (B - COST)) and rate == 1.0


def test_coin_once_per_pair_per_step_from_main_stream():
    m = AlternatingAsyncModel(_cfg(9303))
    calls = []
    real = m._draw_first_donor
    m._draw_first_donor = lambda n: calls.append(n) or real(n)
    for _ in range(5):
        m.step()
        assert calls[-1] == len(m.current_pairs) == 100
    assert len(calls) == 5
    probe = AlternatingAsyncModel(_cfg(9304))
    twin = np.random.default_rng(9304)
    twin.bit_generator.state = probe.rng.bit_generator.state
    assert np.array_equal(probe._draw_first_donor(100), twin.random(100) < 0.5)


def test_step_accounting():
    m = AlternatingAsyncModel(_cfg(9305))
    acts = []
    m._after_turn = lambda a: acts.extend(a)
    payoff, rate = m._play_pair_games()
    assert len(acts) == 600  # 100 pairs x 6 turns
    per_donor = defaultdict(int)
    for donor, _, _ in acts:
        per_donor[donor] += 1
    assert set(per_donor.values()) == {3}
    gives = sum(a for _, _, a in acts)
    assert rate == gives / 600
    assert math.isclose(payoff.sum(), gives * (B - COST))


# --- the control -------------------------------------------------------------------------------------------


def _shuffled(seed=9310, **extra):
    return ShuffledAlternatingAsyncModel(rung3.model_config("shuffled", seed, steps=10) | extra)


def test_redirect_fallback_exclusion_and_fresh_draws():
    m = _shuffled()
    m._met_snapshot = np.zeros_like(m.met)
    assert m._record_source(0, 1) == NO_RECORD
    m._met_snapshot[0, 1] = True
    assert m._record_source(0, 1) == NO_RECORD
    m._met_snapshot[0, [4, 9]] = True
    assert {m._record_source(0, 1) for _ in range(200)} == {4, 9}
    m.met[0, 17] = True  # the live matrix is not read
    assert 17 not in {m._record_source(0, 1) for _ in range(200)}


def test_redirected_reads_use_the_right_cells():
    m = _shuffled()
    a, j, x = 0, 1, 2
    m._met_snapshot = np.zeros_like(m.met)
    m._met_snapshot[a, [j, x]] = True
    act = np.full_like(m.last_action, C)
    m.strategy[a] = STRATEGY_IDS["TFT"]
    act[x, a] = D
    assert m._choose_action(a, j, act, m.last_payoff) == D
    act[x, a] = C
    act[j, a] = D  # the true partner's record is ignored
    assert m._choose_action(a, j, act, m.last_payoff) == C
    # WSLS: both cells from the same source x
    m.strategy[a] = STRATEGY_IDS["WSLS"]
    for own, other, expected in ((C, C, C), (D, C, D), (C, D, D), (D, D, C)):
        act[a, x], act[x, a] = own, other
        act[a, j], act[j, a] = C, C  # true-partner record would always give C
        assert m._choose_action(a, j, act, m.last_payoff) == expected
    # default when no other met partner
    m._met_snapshot[a, x] = False
    m.strategy[a] = STRATEGY_IDS["TFT"]
    assert m._choose_action(a, j, act, m.last_payoff) == C


def test_met_set_per_turn_and_visible_next_turn():
    cfg = rung3.model_config("shuffled", 9311, steps=10)
    cfg["initial_strategy_frequencies"] = {"ALLD": 0, "ALLC": 0, "TFT": 1, "GTFT": 0, "WSLS": 0}
    m = ShuffledAlternatingAsyncModel(cfg)
    snaps = []
    real = m._before_turn

    def before():
        real()
        snaps.append(m._met_snapshot.copy())

    m._before_turn = before
    m.step()
    assert not snaps[0].any()
    assert snaps[1].sum() == 2 * len(m.current_pairs)
    assert all(np.array_equal(snaps[t], snaps[1]) for t in range(1, 6))


class _TruePartner(ShuffledAlternatingAsyncModel):
    def _record_source(self, actor, partner):
        return partner


def test_true_partner_redirect_reproduces_the_test_model():
    for seed, extra in ((9320, {}), (9321, {"partner_persistence_probability": 0.0}),
                        (9322, {"action_error_probability": 0.05})):
        base = AlternatingAsyncModel(rung3.model_config("test", seed, steps=10) | extra)
        sub = _TruePartner(rung3.model_config("shuffled", seed, steps=10) | extra)
        for _ in range(400):
            assert base.step() == sub.step()
        assert np.array_equal(base.last_action, sub.last_action)


def test_shuffle_draws_leave_the_main_stream_untouched():
    extra = {"initial_strategy_frequencies": {"ALLD": 0, "ALLC": 0, "TFT": 1, "GTFT": 0, "WSLS": 0}}
    base = AlternatingAsyncModel(rung3.model_config("test", 9330, steps=10) | extra)
    sub = _shuffled(9330, **extra)
    for _ in range(200):
        assert base.step() == sub.step()
    assert sub.redirected_reads > 0
    assert repr(base.rng.bit_generator.state) == repr(sub.rng.bit_generator.state)


def _force_replacement(model, parent, death, mutate):
    class Rng:
        def choice(self, n, p=None):
            return parent

        def integers(self, lo, hi=None):
            return death if hi == model.n_sites else 1

        def random(self):
            return 0.0 if mutate else 1.0

    real = model.rng
    model.cfg["mutation_rate"] = 0.5
    model.rng = Rng()
    model._apply_moran_replacement(np.zeros(model.n_sites))
    model.rng = real


def test_met_follows_the_three_replacement_branches():
    for parent, death, mutate, cleared in ((5, 5, False, False), (5, 5, True, True), (6, 5, False, True)):
        m = _shuffled(9340)
        for _ in range(30):
            m.step()
        m.met[5, 7] = m.met[7, 5] = True
        _force_replacement(m, parent, death, mutate)
        assert (not m.met[5].any() and not m.met[:, 5].any()) == cleared


# --- runner ------------------------------------------------------------------------------------------------


def test_arm_configurations():
    t, s, p = (rung3.model_config(a, 9350) for a in rung3.ARMS)
    assert t == s
    assert {k for k in t if t[k] != p[k]} == {"partner_persistence_probability"}
    assert p["partner_persistence_probability"] == 0.0
    assert (t["temptation_payoff"], t["reward_payoff"], t["punishment_payoff"], t["sucker_payoff"]) == (
        1.5, 1.0, 0.0, -0.5)
    assert rung3.SEEDS == list(range(300, 400))


def test_short_arm_runs_are_deterministic():
    for arm in rung3.ARMS:
        assert rung3.run_arm(arm, 9360, steps=50) == rung3.run_arm(arm, 9360, steps=50)


def _rows(test_ok, shuffled_ok):
    rows = []
    for arm, ok in (("test", test_ok), ("shuffled", shuffled_ok), ("p0", 100)):
        for k, seed in enumerate(rung3.SEEDS):
            good = k < ok
            rows.append({"arm": arm, "seed": seed, "final_mean_cooperation_rate": 0.9 if good else 0.1,
                         "final_reciprocal_strategy_frequency": 0.9 if good else 0.1,
                         "final_ALLD_frequency": 0.0 if good else 0.9,
                         "final_threshold_success": int(good)})
    return rows


def test_verdict_boundaries():
    assert rung3.verdict(_rows(80, 20))[0] is True
    assert rung3.verdict(_rows(79, 20))[0] is False
    assert rung3.verdict(_rows(80, 21))[0] is False


def test_invalid_rows_give_no_verdict():
    for mutate in (
        lambda r: r[150].update(final_ALLD_frequency=math.nan),
        lambda r: r[3].update(final_mean_cooperation_rate=1.2),
        lambda r: r[7].update(final_threshold_success=2),
        lambda r: r[7].update(final_threshold_success=0),  # contradicts its endpoints
        lambda r: r[150].update(final_threshold_success=1),
        lambda r: r[7].update(final_threshold_success=1.9),
        lambda r: r[7].update(seed=300.9),
        lambda r: r.pop(),
        lambda r: r.append(dict(r[0])),
    ):
        rows = _rows(80, 20)
        mutate(rows)
        with pytest.raises(RuntimeError):
            rung3.verdict(rows)


def test_endpoint_boundaries_are_inclusive():
    assert rung3.meets_endpoints(0.60, 0.50, 0.25)
    assert not rung3.meets_endpoints(0.5999, 0.50, 0.25)
    assert not rung3.meets_endpoints(0.60, 0.4999, 0.25)
    assert not rung3.meets_endpoints(0.60, 0.50, 0.2501)


def test_run_arm_reads_the_final_history_entry(monkeypatch):
    class Stub:
        def __init__(self, cfg):
            self.history = []

        def step(self):
            if len(self.history) < 2:  # earlier entries fail every endpoint
                self.history.append({"mean_cooperation_rate": 0.0, "reciprocal_strategy_frequency": 0.0,
                                     "ALLD_frequency": 1.0})
            else:
                self.history.append({"mean_cooperation_rate": 0.60, "reciprocal_strategy_frequency": 0.50,
                                     "ALLD_frequency": 0.25})
            self.strategy = None  # post-replacement state is not read

    monkeypatch.setitem(rung3.ARM_SETUP, "test", (Stub, rung3.ARM_SETUP["test"][1]))
    row = rung3.run_arm("test", 9370, steps=3)
    assert row["final_threshold_success"] == 1
    assert (row["final_mean_cooperation_rate"], row["final_reciprocal_strategy_frequency"],
            row["final_ALLD_frequency"]) == (0.60, 0.50, 0.25)


def test_control_same_turn_writes_do_not_leak_between_pairs():
    # Two pairs; 0 has met 2 before. In turn 1, 2 donates D to 3 and 0 donates to 1 reading its record of 2.
    # 0 must read 2's act toward 0 (from the earlier meeting), and no same-turn write of 2 can enter it.
    class Two(ShuffledAlternatingAsyncModel):
        def _sample_interaction_pairs(self):
            self.current_pairs = [(0, 1), (2, 3)]
            return self.current_pairs

        def _draw_first_donor(self, n):
            return np.array([True, True])

    cfg = rung3.model_config("shuffled", 9380, steps=10) | {"n_sites": 4}
    m = Two(cfg)
    m.strategy[:] = [STRATEGY_IDS["TFT"], STRATEGY_IDS["ALLC"], STRATEGY_IDS["ALLD"], STRATEGY_IDS["ALLC"]]
    m.met[0, 2] = m.met[2, 0] = True
    m.last_action[2, 0] = C  # 2 gave to 0 last time
    acts = []
    m._after_turn_orig = m._after_turn
    m._after_turn = lambda a: (acts.append(list(a)), m._after_turn_orig(a))
    m._play_pair_games()
    assert acts[0][0] == (0, 1, C)  # read last_action[2, 0] = C, not anything 2 did this turn
    assert acts[0][1] == (2, 3, D)
    # From turn 3 on, 0 may also read its record of 1 (met in turn 1); 1 always gave, 2's record toward 0 is C.
    assert all(a[0][2] == C for a in acts[2::2])


def test_wsls_redirect_draws_one_source_for_both_cells():
    m = _shuffled(9390)
    a, j = 0, 1
    m._met_snapshot = np.zeros_like(m.met)
    m._met_snapshot[a, [j, 2, 3]] = True
    calls = []
    sources = iter([2, 3])
    m._record_source = lambda actor, partner: calls.append(1) or next(sources)
    act = np.full_like(m.last_action, C)
    m.strategy[a] = STRATEGY_IDS["WSLS"]
    act[a, 2], act[2, a] = D, C  # source 2: (D, C) -> stay at D
    act[a, 3], act[3, a] = C, D  # source 3: (C, D) -> switch to D
    act[a, 3], act[3, a] = C, C  # make source 3 give C, so mixing 2 and 3 would be visible
    assert m._choose_action(a, j, act, m.last_payoff) == D  # from source 2 alone
    assert len(calls) == 1
    assert m._choose_action(a, j, act, m.last_payoff) == C  # next decision: fresh draw, source 3
    assert len(calls) == 2


def test_records_do_not_change_while_a_turn_is_being_decided():
    for cls in (AlternatingAsyncModel, ShuffledAlternatingAsyncModel):
        m = cls(rung3.model_config("shuffled" if cls is ShuffledAlternatingAsyncModel else "test", 9395, steps=10))
        for _ in range(20):
            m.step()
        turn_start = {}
        real_before, real_choose = m._before_turn, m._choose_action

        def before():
            real_before()
            turn_start["a"] = m.last_action.copy()

        def choose(actor, partner, last_action, last_payoff):
            assert np.array_equal(m.last_action, turn_start["a"])  # no write before all donors decided
            return real_choose(actor, partner, last_action, last_payoff)

        m._before_turn, m._choose_action = before, choose
        m.step()
