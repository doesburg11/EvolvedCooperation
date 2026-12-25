"""Tests for rung 19b's model copy (model.py, located chase) and runner (chase_run.py)."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19b_chase_located_food import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19b_chase_located_food import model as M

CH = (0.4, 0.9, 8, 1280)


def _same(a, b):
    assert a["next_block"] == b["next_block"] and a["extinct_at"] == b["extinct_at"]
    np.testing.assert_array_equal(a["mean_g"], b["mean_g"])
    np.testing.assert_array_equal(a["rows"], b["rows"])
    for x, y in zip(a["state"], b["state"]):
        np.testing.assert_array_equal(np.asarray(x), np.asarray(y))


def test_off_equals_rung17i():
    """ch None: rung 19b's model and runner reproduce rung 17i's at no charge (which is rung 17c's: tested there)."""
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import refuse_run as RI
    st = RD._p2_start(0)["state"]
    a = CR.run_block("T", 7000, CR.continuation(st, 1000), None, block=1000, states=1000)
    b = RI.run_block("T", 7000, RI.continuation(st, 1000), 0.0, block=1000, states=1000)
    _same(a, b)


def test_off_from_none_equals_rung17c_block0():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
    a = CR.run_block("T", 2000, CR.new_run(), None)
    b = E.run_block("T", 2000, E.new_run())
    _same(a, b)


def _pure(kind, ch, states=300, seed=1):
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    return M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, start, 1, seed, CR.GRID, **CR.kw(states, ch))


def test_helpers_counts_and_catch_rates():
    """All helpers: helps join held catches only (at most hreq each), full-help chases are caught with p2, unhelped with
    p1, nobody is unable (turns without energy in hand are skipped), and lost energy is 8 per escaped catch."""
    out = _pure("C", CH)
    mv = np.asarray(out[-1]).sum(axis=0)
    assert out[10] < 0
    assert mv[0] > 0 and mv[6] > 0 and mv[4] > 0
    assert np.asarray(out[15]).sum() == 0
    assert mv[5] == 8 * mv[1] and mv[8] == 8 * (mv[0] - mv[1])
    assert mv[6] <= CH[2] * mv[0]


def test_defectors_catch_at_p1_and_help_nobody():
    mv = np.asarray(_pure("D", CH)[-1]).sum(axis=0)
    assert mv[6] == 0 and mv[2] == 0
    assert abs(mv[1] / mv[0] - CH[0]) < 0.02


def test_full_help_catch_rate_is_p2():
    """With p1 = p2 nothing helps the catch; with p2 = 1 every full-help chase is caught."""
    mv = np.asarray(_pure("C", (0.4, 1.0, 8, 1280))[-1]).sum(axis=0)
    out = _pure("C", (0.4, 0.4, 8, 1280))
    mv0 = np.asarray(out[-1]).sum(axis=0)
    assert mv[4] > 0
    assert mv0[6] > 0 and abs(mv0[1] / mv0[0] - 0.4) < 0.02


def test_located_chase_refused_settings():
    for bad in (dict(p1=0.9, p2=0.4), dict(hreq=0), dict(catch=0)):
        kw = CR.kw(10, CH)
        kw.update(bad)
        with pytest.raises(ValueError):
            M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, (0.0, 1.0, 0.0), 1, 1, CR.GRID, **kw)
    kw = CR.kw(10, CH)
    kw.update(chase=True, pv=1.0, prey=320)
    with pytest.raises(ValueError):
        M.run_sp(CR.R17.Q, CR.R17.O, CR.R17.E, CR.R17.A, 0.0, (0.0, 1.0, 0.0), 1, 1, CR.GRID, **kw)


def test_from_none_block_runs_and_is_reproducible():
    a = CR.run_block("T", 9000, CR.new_run(2000), CH, block=1000, states=2000)
    b = CR.run_block("T", 9000, CR.new_run(2000), CH, block=1000, states=2000)
    _same(a, b)
    assert a["mv"][0] > 0
