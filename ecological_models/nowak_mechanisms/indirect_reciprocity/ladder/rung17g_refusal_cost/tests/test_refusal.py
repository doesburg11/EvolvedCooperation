"""Tests for rung 17g's model copy (model.py, parameter rcost) and run_block (refuse_run.py)."""

from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17g_refusal_cost import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17g_refusal_cost import refuse_run as RR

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
