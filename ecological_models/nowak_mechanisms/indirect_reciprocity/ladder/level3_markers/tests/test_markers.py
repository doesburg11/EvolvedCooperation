"""Tests for the marker flag (level-3 test, Part B). Settings as rung 17b's runner, smaller grids and few steps."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level3_markers import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M17
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import run as R17

GRID, N = (20, 15), 300
FOOD = 296          # a multiple of the catch size 8


def _run(mod, start, arm, seed, gens, **kw):
    return mod.run(R17.Q, R17.O, R17.E, R17.A, 0.001, start, arm, seed, gens=gens, n=N, k=R17.K, b=R17.B_, c=R17.C_,
                   s=R17.S_, pe=R17.P_EMP, r=R17.R_REP, memory=R17.MEMORY, lam=R17.LAM, kappa=R17.KAPPA, food=FOOD,
                   starve=R17.STARVE, theta=R17.THETA, free_space=R17.FREE_SPACE, space=R17.SPACE, grid=GRID,
                   ro=R17.RO, fcap=R17.FCAP, share=R17.SHARE, forage=R17.FORAGE, pdeath=R17.PDEATH, catch=R17.CATCH,
                   genes=True, sigma=R17.SIGMA, rand_place=R17.RAND_PLACE, imit_p=0.0, **kw)


def _same(a, b):
    for x, y in zip(a, b):
        x, y = np.asarray(x), np.asarray(y)
        assert x.shape == y.shape and np.array_equal(x, y, equal_nan=True)


@pytest.mark.parametrize("arm", [0, 1])
def test_flag_off_equals_rung17b(arm):
    start = (0.0, 0.02, 0.98)
    _same(_run(M, start, arm, 5, 30), _run(M17, start, arm, 5, 30))


def test_marker_run_conserves_labels_and_population():
    # labels are founder lineages: state 0 holds 6 markers, 6 discriminators, 288 defectors; the marker run and the
    # run with those 6 as ALLD-labelled defectors start equal and agree after the first transition (same draws so far)
    with_m = _run(M, (0.02, 0.02, 0.96), 0, 1, 3, markers=True)
    without = _run(M, (0.0, 0.02, 0.98), 0, 1, 3)
    cm, cw = with_m[0], without[0]
    assert tuple(cm[0]) == (288, 6, 300) and tuple(cw[0]) == (294, 0, 300)
    assert cm[1, 2] == cw[1, 2] and cm[1, 0] + cm[1, 1] == cw[1, 0]


def test_disc_defect_calibration_start():
    out = _run(M, (0.02, 0.02, 0.96), 0, 4, 1, markers=True, disc_defect=True)
    gs = np.asarray(out[17])
    assert gs[0, 0] == 0.0 and gs[0, 1] == 0.0
    with pytest.raises(ValueError):
        _run(M, (0.02, 0.02, 0.96), 0, 4, 1, disc_defect=True)


def test_marker_start_genes():
    out = _run(M, (0.02, 0.02, 0.96), 0, 4, 0 + 1, markers=True)
    gs = np.asarray(out[17])
    # state 0: mean g = 6 / 300 (discriminators only), mean b = 0
    assert gs[0, 0] == pytest.approx(6 / 300) and gs[0, 1] == 0.0


def test_markers_need_genes():
    with pytest.raises(ValueError):
        M.run(R17.Q, R17.O, R17.E, R17.A, 0.001, (0.02, 0.02, 0.96), 0, 1, gens=2, n=N, markers=True, space=True,
              free_space=True, grid=GRID, memory=True, lam=0.5, kappa=4.0, food=FOOD, starve=True, r=0.5, genes=False)
