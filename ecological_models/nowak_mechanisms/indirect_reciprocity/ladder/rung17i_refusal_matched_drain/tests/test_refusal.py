"""Tests for rung 17i's model copy (model.py, parameters rcost and rmode) and run_block (refuse_run.py)."""

from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import refuse_run as RR

RAW17E = Path.home() / "simulation_results" / "ir_rung17e"
SHORT, BLK = 3000, 1000
K, C = 10.0, 1.0


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    np.testing.assert_array_equal(a["imm"], b["imm"])
    for x, y in zip(a["state"], b["state"]):
        np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def _cont(st, states=SHORT):
    return RR.continuation(st, states)


def test_zero_charge_reproduces_rung17e_R_block0():
    """rcost 0, from Part 2 start 0 with seed 4000: block 0 equals rung 17e's saved R run (no charge)."""
    run = RR.run_block("T", 4000, RR.continuation(RD._p2_start(0)["state"], RD.P2_STATES), 0.0)
    saved = np.load(RAW17E / "p2_R_0.npz")
    np.testing.assert_array_equal(run["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])
    np.testing.assert_array_equal(run["rows"], saved["rows"][:len(run["rows"])])
    assert run["mv"].sum() == 0.0


def test_zero_charge_reproduces_rung17c_block0():
    a = RR.run_block("T", 2000, RR.new_run(), 0.0)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)


def _sp(st, rc, gens=1500, seed=4000):
    """Model run from state st with mutation off (mu = 0: offspring keep their parent's G and Bg)."""
    return M.run_sp(RR.R17.Q, RR.R17.O, RR.R17.E, RR.R17.A, 0.0, None, RR.V._arm("T"), seed, RR.GRID, return_state=True,
                    init=st, reseed=True, **RR.kw(gens, rc))


def test_no_charge_when_standing_changes_nothing():
    """With Bg = G for everyone and no mutation, standing never changes a decision: nothing is charged, and the run
    equals rcost 0 (no random number is drawn for the charge)."""
    st = list(RD._p2_start(0)["state"])
    st[8] = np.array(st[7], copy=True)
    a = _sp(tuple(np.array(x, copy=True) if isinstance(x, np.ndarray) else x for x in st), 1.0)
    b = _sp(tuple(np.array(x, copy=True) if isinstance(x, np.ndarray) else x for x in st), 0.0)
    assert np.asarray(a[-1])[:, 4].sum() == 0 and np.asarray(a[-1])[:, 0].sum() == 0.0
    np.testing.assert_array_equal(np.asarray(a[0]), np.asarray(b[0]))
    np.testing.assert_array_equal(np.asarray(a[22]), np.asarray(b[22]))


def test_defectors_are_never_charged():
    """With G = 0 for everyone and no mutation, no one would help a receiver in good standing: no refusal is by
    standing."""
    st = list(RD._p2_start(0)["state"])
    st[7] = np.zeros_like(st[7])
    st[8] = np.zeros_like(st[8])
    a = _sp(tuple(st), 1.0, gens=500)
    assert np.asarray(a[-1])[:, 4].sum() == 0


@pytest.mark.parametrize("rc", [0.5, 1.0])
def test_charge_per_refusal(rc):
    st = RD._p2_start(0)["state"]
    r = RR.run_block("T", 4000, _cont(st), rc, block=BLK, states=SHORT)
    assert r["mv"][4] > 0
    assert r["mv"][0] == pytest.approx(r["mv"][4] * rc * C / K)          # due = refusals x rcost c / k
    assert abs(r["mv"][0] - (r["mv"][1] + r["mv"][2] + r["mv"][3])) < 1e-9 * max(1.0, r["mv"][0])
    z = RR.run_block("T", 4000, _cont(st), 0.0, block=BLK, states=SHORT)
    assert not np.array_equal(z["mean_g"], r["mean_g"]) or not np.array_equal(z["rows"], r["rows"])


def test_refusal_by_standing_predicate():
    f = M.refusal_by_standing
    assert f(True, False, 0.3, 0.9, 0.1)            # bg <= u < g, bad seen, no intent: charged
    assert not f(False, False, 0.3, 0.9, 0.1)       # standing not consulted or seen good
    assert not f(True, True, 0.05, 0.9, 0.1)        # intends to help
    assert not f(True, False, 0.95, 0.9, 0.1)       # would not have helped a good receiver either
    assert not f(True, False, 0.05, 0.9, 0.1)       # u < bg: inconsistent with no intent; not charged
    assert f(True, False, 0.1, 0.9, 0.1)            # u == bg: no intent (u < bg fails), charged


def test_check_refusal():
    assert M.check_refusal(1.0, 0.9, 0.1, 0.0) == 0
    assert M.check_refusal(0.05, 0.0, 0.1, 0.05) == 0
    assert M.check_refusal(1.0, 0.95, 0.1, 0.0) > 0          # paid the wrong amount
    assert M.check_refusal(1.0, 0.95, 0.1, 0.05) > 0         # unpaid although the store is not empty
    assert M.check_refusal(0.05, -0.05, 0.1, 0.0) > 0        # negative store


@pytest.mark.parametrize("rc", [-0.1, 1.1, float("nan")])
def test_rcost_out_of_range_refused(rc):
    with pytest.raises(ValueError):
        RR.run_pure("C", 1, rc, states=10)


def test_rcost_needs_genes_and_share():
    with pytest.raises(ValueError):
        M.run_sp(0.8, 0.5, 0.0, 0.0, 0.0, (0.0, 1.0, 0.0), 1, 1, (8, 8), gens=5, n=64, r=0.5, food=100, fcap=4,
                 share=False, genes=True, rcost=0.5)


# ------------------------------------------------------------------ rung 17h: debt

def test_debt_accounting_and_little_unpaid():
    """With the full charge, from Part 2 start 0: every charge is paid at once, later from debt, lost at death or written
    off (due = paid at the charge + paid later + unpaid; unpaid = lost + written off), and far less is unpaid than without
    a debt (rung 17g's model, same start and seed)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17g_refusal_cost import refuse_run as RG
    st = RD._p2_start(0)["state"]
    a = RR.run_block("T", 5000, RR.continuation(st, SHORT), 1.0, block=SHORT, states=SHORT)
    mv = a["mv"]
    assert mv[0] > 0 and mv[6] > 0
    assert abs(mv[1] - (mv[7] + mv[8])) <= 1e-9 * mv[0]
    assert abs((mv[2] + mv[3]) + mv[1] - mv[0]) <= 1e-9 * mv[0]      # all paid (now or later) or unpaid
    g = RG.run_block("T", 5000, RG.continuation(st, SHORT), 1.0, block=SHORT, states=SHORT)
    assert mv[1] / mv[0] < 0.01 < g["mv"][1] / g["mv"][0]


def test_pay_debt_unit():
    store = np.array([0.05, 0.5]); net = np.zeros(2); debt = np.array([0.1, 0.1]); G = np.array([1.0, 0.0])
    mv = np.zeros(M.NMV)
    assert M.pay_debt(0, store, net, debt, K, G, mv) == pytest.approx(0.05)
    assert store[0] == 0.0 and debt[0] == pytest.approx(0.05) and net[0] == pytest.approx(-0.5)
    assert M.pay_debt(1, store, net, debt, K, G, mv) == pytest.approx(0.1)
    assert debt[1] == 0.0 and store[1] == pytest.approx(0.4)
    assert mv[6] == pytest.approx(0.15) and mv[2] == pytest.approx(0.05) and mv[3] == pytest.approx(0.1)


def test_zero_charge_equals_rung17g():
    """rcost 0: rung 17h's model equals rung 17g's (no debt, no draw)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17g_refusal_cost import refuse_run as RG
    st = RD._p2_start(1)["state"]
    a = RR.run_block("T", 5001, RR.continuation(st, BLK), 0.0, block=BLK, states=BLK)
    b = RG.run_block("T", 5001, RG.continuation(st, BLK), 0.0, block=BLK, states=BLK)
    _same(a, b)
    assert a["mv"].sum() == 0.0


def test_write_off_only_at_the_end_of_a_model_call():
    """Debts are written off only in the last state of each run_sp call (the runner calls it once per 200 states)."""
    out = _sp(RD._p2_start(0)["state"], 1.0, gens=200, seed=5000)
    mv = np.asarray(out[-1])
    assert mv.shape[1] == M.NMV == 9
    assert (mv[:-1, 8] == 0.0).all()
    np.testing.assert_allclose(mv[:, 1], mv[:, 7] + mv[:, 8], rtol=0, atol=1e-12)
    assert mv[:, 6].sum() > 0.0


def test_runner_calls_the_model_every_200_states():
    assert RR.IMM_EVERY == 200


# ------------------------------------------------------------------ rung 17i: rmode and the cumulative record

def test_rmode0_equals_rung17h_at_full_charge():
    """rmode 0 is rung 17h's model: same run, same payment record, at rcost 1."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17h_refusal_debt import refuse_run as RH
    st = RD._p2_start(2)["state"]
    a = RR.run_block("T", 6002, RR.continuation(st, BLK), 1.0, block=BLK, states=BLK, rmode=0)
    b = RH.run_block("T", 6002, RH.continuation(st, BLK), 1.0, block=BLK, states=BLK)
    _same(a, b)
    np.testing.assert_array_equal(a["mv"], b["mv"])


def _sp_m(st, rc, rmode, gens=500, seed=4000):
    return M.run_sp(RR.R17.Q, RR.R17.O, RR.R17.E, RR.R17.A, 0.0, None, RR.V._arm("T"), seed, RR.GRID,
                    return_state=True, init=st, reseed=True, **RR.kw(gens, rc, rmode))


def _copy(st):
    return tuple(np.array(x, copy=True) if isinstance(x, np.ndarray) else x for x in st)


def test_matched_drain_charges_where_refusals_are_not():
    """Bg = G for everyone (standing changes no decision): rmode 0 charges nothing, rmode 1 charges every meeting seen
    bad; with G = Bg = 0 (all defectors) rmode 1 still charges, rmode 0 does not."""
    st = list(RD._p2_start(0)["state"])
    st[8] = np.array(st[7], copy=True)
    a0 = np.asarray(_sp_m(_copy(st), 1.0, 0)[-1])
    a1 = np.asarray(_sp_m(_copy(st), 1.0, 1)[-1])
    assert a0[:, 4].sum() == 0 and a1[:, 4].sum() > 0
    assert a1[:, 0].sum() == pytest.approx(a1[:, 4].sum() * C / K)
    st[7] = np.zeros_like(st[7]); st[8] = np.zeros_like(st[8])
    assert np.asarray(_sp_m(_copy(st), 1.0, 0)[-1])[:, 4].sum() == 0
    assert np.asarray(_sp_m(_copy(st), 1.0, 1)[-1])[:, 4].sum() > 0


def test_matched_drain_charges_more_meetings_than_refusals():
    """From an established start, rmode 1 charges at least as many meetings as rmode 0 charges refusals (every refusal
    by standing is a meeting seen bad); both take energy of the same order."""
    st = RD._p2_start(0)["state"]
    r0 = RR.run_block("T", 6000, _cont(st), 1.0, block=BLK, states=SHORT, rmode=0)
    r1 = RR.run_block("T", 6000, _cont(st), 1.0, block=BLK, states=SHORT, rmode=1)
    assert r1["mv"][4] >= r0["mv"][4] > 0
    assert 0.5 < r1["mv"][0] / r0["mv"][0] < 3.0


def test_rmode_refused():
    with pytest.raises(ValueError):
        _sp_m(RD._p2_start(0)["state"], 1.0, 2, gens=5)


@pytest.mark.parametrize("rmode", [0, 1])
def test_cumulative_record(rmode):
    """run["mvc"] has a row every 100 states; the last row equals the run's due and unpaid totals; it never falls."""
    st = RD._p2_start(0)["state"]
    r = RR.run_block("T", 6000, _cont(st), 1.0, block=BLK, states=SHORT, rmode=rmode)
    r = RR.run_block("T", 6000, r, 1.0, block=BLK, states=SHORT, rmode=rmode)
    m = r["mvc"]
    np.testing.assert_array_equal(m[:, 0], np.arange(100, 2 * BLK + 1, 100))
    assert m[-1, 1] == pytest.approx(r["mv"][0]) and m[-1, 2] == pytest.approx(r["mv"][1])
    assert (np.diff(m[:, 1]) >= 0).all() and (np.diff(m[:, 2]) >= -1e-15).all()
    np.testing.assert_array_equal(m[:, 0], r["rows"][:, 0])
