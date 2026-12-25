"""Tests for rung 19a's model copy (model.py, chase rule) and runner block (chase_run.py)."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import model as M

K = 10
CH = (0.1, 0.8, 0.5 / (K * 0.1))


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    for x, y in zip(a["state"], b["state"]):
        np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def test_chase_off_equals_rung17i():
    """ch None: rung 19a's model and runner reproduce rung 17i's at no charge (which is rung 17c's: tested there)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import refuse_run as RI
    st = RD._p2_start(0)["state"]
    a = CR.run_block("T", 7000, CR.continuation(st, 1000), None, block=1000, states=1000)
    b = RI.run_block("T", 7000, RI.continuation(st, 1000), 0.0, block=1000, states=1000)
    _same(a, b)


def test_chase_off_from_none_equals_rung17c_block0():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
    a = CR.run_block("T", 2000, CR.new_run(), None)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)


def _pure(kind, ch, states=300, seed=1):
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    return M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, start, 1, seed, CR.GRID, **CR.kw(states, ch))


def test_chase_counts():
    """All discriminators: every prey is chased once (k x prey x states while alive), every help joins exactly one chase,
    none is left unused, catch rates are p1 unhelped and p2 helped, and the energy caught is caught x pv."""
    out = _pure("C", CH, states=300)
    mv = np.asarray(out[-1]).sum(axis=0)
    assert out[10] < 0
    assert mv[0] == K * CR.PREY * 300
    assert mv[6] == mv[2] > 0 and mv[4] == 0
    alone = (mv[1] - mv[3]) / (mv[0] - mv[2])
    helped = mv[3] / mv[2]
    assert abs(alone - CH[0]) < 0.01 and abs(helped - CH[1]) < 0.01
    assert mv[5] == pytest.approx(mv[1] * CH[2])


def test_defectors_give_no_help_and_catch_at_p1():
    out = _pure("D", CH, states=200)
    mv = np.asarray(out[-1]).sum(axis=0)
    assert mv[6] == 0 and mv[2] == 0
    assert abs(mv[1] / mv[0] - CH[0]) < 0.01


def test_no_gain_control_help_changes_no_catch_rate():
    """p2 = p1: helping still costs c / k but does not raise the catch rate."""
    ch = (0.2, 0.2, 0.35)
    mv = np.asarray(_pure("C", ch, states=200)[-1]).sum(axis=0)
    assert mv[2] > 0
    assert abs(mv[3] / mv[2] - 0.2) < 0.01 and abs((mv[1] - mv[3]) / (mv[0] - mv[2]) - 0.2) < 0.01


def test_pick_chaser():
    W, H = 5, 4
    grid = -np.ones(W * H, np.int64)
    pos = np.array([6, 7, 11, 12], np.int64)
    for i, c2 in enumerate(pos):
        grid[c2] = i
    nb = np.empty(8, np.int64)
    pc = np.array([0, 1, 1, 0], np.int64)
    hcnt = np.array([0, 1, 0, 0], np.int64)
    for _ in range(50):
        j, d = M.pick_chaser(0, pos, grid, W, H, nb, pc, hcnt)
        assert j == 2 and d == 3                        # 1 is fully helped, 3 has no chase
    pc[2] = 0
    j, d = M.pick_chaser(0, pos, grid, W, H, nb, pc, hcnt)
    assert j == -1 and d == 3


@pytest.mark.parametrize("bad", [dict(p1=0.5, p2=0.4), dict(p1=-0.1, p2=0.5), dict(pv=0.0), dict(prey=0)])
def test_chase_settings_refused(bad):
    k = CR.kw(10, CH)
    k.update(bad)
    with pytest.raises(ValueError):
        M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, (0.0, 1.0, 0.0), 1, 1, CR.GRID, **k)


def test_chase_needs_no_charge():
    k = CR.kw(10, CH)
    k["rcost"] = 0.5
    with pytest.raises(ValueError):
        M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, (0.0, 1.0, 0.0), 1, 1, CR.GRID, **k)


def test_from_none_block_runs_and_is_reproducible():
    a = CR.run_block("T", 9999, CR.new_run(2000), CH, block=1000, states=2000)
    b = CR.run_block("T", 9999, CR.new_run(2000), CH, block=1000, states=2000)
    _same(a, b)
    assert a["mv"][0] > 0
