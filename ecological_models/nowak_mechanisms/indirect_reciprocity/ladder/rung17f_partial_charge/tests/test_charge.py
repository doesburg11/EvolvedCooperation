"""Tests for rung 17f's model copy (model.py, parameter cfrac) and run_block (charge_run.py)."""

from pathlib import Path

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as ME
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import charge_run as CR

RAW17E = Path.home() / "simulation_results" / "ir_rung17e"
SHORT, BLK = 3000, 1000


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    np.testing.assert_array_equal(a["imm"], b["imm"])
    if a["state"] is None:
        assert b["state"] is None
    else:
        for x, y in zip(a["state"], b["state"]):
            np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def test_full_share_reproduces_rung17e_part1_block0():
    """moved True, cfrac 1.0: block 0 of Part 1 run T 6000 equals rung 17e's saved checkpoint and its own run_block."""
    a = CR.run_block("T", 6000, CR.new_run(), True, 1.0)
    b = ME.run_block("T", 6000, ME.new_run(), True)
    _same(a, b)
    np.testing.assert_array_equal(a["mv"], b["mv"])
    saved = np.load(RAW17E / "p1_T_6000.npz")
    np.testing.assert_array_equal(a["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])


def test_full_share_reproduces_rung17e_part2_block0():
    """moved True, cfrac 1.0, from Part 2 start 0 with seed 4000: block 0 equals rung 17e's saved M run."""
    run = CR.run_block("T", 4000, CR.continuation(RD._p2_start(0)["state"], RD.P2_STATES), True, 1.0)
    saved = np.load(RAW17E / "p2_M_0.npz")
    np.testing.assert_array_equal(run["mean_g"][:E.BLOCK], saved["mean_g"][:E.BLOCK])
    np.testing.assert_array_equal(run["rows"], saved["rows"][:len(run["rows"])])


def test_not_moved_reproduces_rung17c_block0():
    a = CR.run_block("T", 2000, CR.new_run(), False, 1.0)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)
    assert a["mv"].sum() == 0.0


def test_zero_share_equals_no_charge():
    """cfrac 0: nothing is due, no bystander is drawn, so the run equals the run without the charge."""
    st = RD._p2_start(0)["state"]
    a = CR.run_block("T", 4000, CR.continuation(st, SHORT), True, 0.0, block=BLK, states=SHORT)
    b = CR.run_block("T", 4000, CR.continuation(st, SHORT), False, 0.0, block=BLK, states=SHORT)
    _same(a, b)
    assert a["mv"][4] > 1000 and a["mv"][0] == 0.0 and a["mv"][5] == 0.0


@pytest.mark.parametrize("f", [0.25, 0.5, 0.75])
def test_partial_share_charges_that_share(f):
    st = RD._p2_start(0)["state"]
    c = CR.run_block("T", 4000, CR.continuation(st, SHORT), True, f, block=BLK, states=SHORT)
    assert c["mv"][4] > 1000
    assert c["mv"][0] == pytest.approx(c["mv"][4] * f * (CR.B3 - 1.0) / 10)     # due = acts x f (b - c) / k, k = 10
    assert abs(c["mv"][0] - (c["mv"][1] + c["mv"][2] + c["mv"][3])) < 1e-6 * c["mv"][0]
    full = CR.run_block("T", 4000, CR.continuation(st, SHORT), True, 1.0, block=BLK, states=SHORT)
    assert not np.array_equal(full["mean_g"], c["mean_g"]) or not np.array_equal(full["rows"], c["rows"])


def test_check_payment_uses_the_share():
    k, b, c = 10.0, 3.0, 1.0
    store = np.array([1.0, 1.0, 1.0])
    d = 0.5 * (b - c) / k
    # total fell by d, nothing unpaid: passes with cfrac 0.5, fails with 1.0
    assert M.check_payment(10.0, 10.0 - d, 0.0, store, -c / k, b / k, b, c, k, 0.5) == 0
    assert M.check_payment(10.0, 10.0 - d, 0.0, store, -c / k, b / k, b, c, k, 1.0) > 0
    # unpaid above the share's due fails
    assert M.check_payment(10.0, 10.0, d + 0.01, store, -c / k, b / k, b, c, k, 0.5) > 0


@pytest.mark.parametrize("f", [-0.1, 1.1, float("nan")])
def test_share_out_of_range_refused(f):
    with pytest.raises(ValueError):
        CR.run_pure("C", 1, True, f, states=10)


def test_pure_runs_accept_the_share():
    a = CR.run_pure("C", 9999, True, 0.5, states=300)
    assert a["due"] > 0 and a["unpaid"] >= 0
    d = CR.run_pure("D", 9999, True, 0.5, states=300)
    assert d["due"] == 0.0
