"""Rung 20a tests: team=None and pdisp=0 reproduce rung 17i; team hunting's rules and energy account; dispersal."""
import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17i_refusal_matched_drain import model as M17
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import team_run as TR

L, R17 = E.L, E.R17
TEAM = TR.TEAM


def kw(g, **x):
    k = L._kw(g, b=3.0)
    k.update(x)
    return k


def run(arm=0, seed=11, gens=300, start=E.START, mu=E.MU, **x):
    return M.run_sp(R17.Q, R17.O, R17.E, R17.A, mu, start, arm, seed, E.GRID, return_state=True, **kw(gens, **x))


def test_identity_with_rung17i():
    a = M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, (0.1, 0.8, 0.1), 0, 3, E.GRID, **kw(400))
    b = M17.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, (0.1, 0.8, 0.1), 0, 3, E.GRID, **kw(400))
    assert len(a) == len(b) + 1
    for x, y in zip(a[:-1], b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)


def test_reproducible():
    a = run(team=TEAM, pdisp=0.3, seed=5)
    b = run(team=TEAM, pdisp=0.3, seed=5)
    assert np.array_equal(np.asarray(a[0]), np.asarray(b[0])) and np.array_equal(np.asarray(a[-1]), np.asarray(b[-1]))


def test_shirkers_never_work_or_catch():
    th = np.asarray(run(team=TEAM, mu=0.0, start=(0.0, 0.0, 1.0))[-1])
    assert th[:, 0].sum() > 0 and th[:, 2].sum() == 0 and th[:, 3].sum() == 0 and th[:, 13].sum() == 0


def test_workers_catch_and_energy_created_matches_successes():
    th = np.asarray(run(team=TEAM, mu=0.0, start=(0.0, 1.0, 0.0))[-1])
    s = th.sum(0)
    assert s[2] > 0 and s[3] > 0
    assert abs(s[13] - s[3] * TEAM[3] / R17.K) < 1e-6
    assert s[1] / s[0] <= TEAM[0] + 1e-12           # teams never exceed tn


def test_nochoice_turns_nobody_away():
    th = np.asarray(run(arm=TR.ARMS["NC"], team=TEAM)[-1])
    assert th[:, 4].sum() == 0 and th[:, 5].sum() == 0


def test_choice_turns_shirkers_away():
    # workers strict (Bg = 0) among shirkers: views become bad for shirkers and some are turned away
    th = np.asarray(run(team=TEAM, mu=0.0, start=(0.0, 0.5, 0.5), gens=200)[-1])
    assert th[:, 4].sum() > 0


def test_dispersal_tiers():
    sp0 = np.asarray(run(team=TEAM, pdisp=0.0, gens=500)[11]).sum(0)
    sp1 = np.asarray(run(team=TEAM, pdisp=1.0, gens=500)[11]).sum(0)
    assert sp1[3] == 0 and sp1[4] == 0 and sp1[5] > 0
    assert sp0[3] > 10 * max(sp0[5], 1)


def test_validation():
    with pytest.raises(ValueError):
        run(arm=TR.ARMS["NC"])                                   # NOCHOICE needs team
    with pytest.raises(ValueError):
        run(team=(1, 2.0, 4.0, 10.0, 1.0, 0.25))                 # tn < 2
    with pytest.raises(ValueError):
        run(team=TEAM, pdisp=1.5)
    with pytest.raises(ValueError):
        run(team=TEAM, rcost=0.5)


def test_hunt_p():
    assert M.hunt_p(0, 2.0, 4.0) == 0.0
    assert abs(M.hunt_p(2, 2.0, 4.0) - 0.5) < 1e-12
    assert abs(M.hunt_p(4, 2.0, 4.0) - 256 / 272) < 1e-12


def test_slope_within_state():
    # two states with different means but no within-state association: slope 0, not 1
    th = np.zeros((2, M.NTM))
    for t, (g, gb) in enumerate([((0.1, 0.1, 0.3, 0.3), (0.3, 0.1, 0.1, 0.3)), ((0.9, 0.9, 0.7, 0.7), (0.7, 0.9, 0.9, 0.7))]):
        g, gb = np.array(g), np.array(gb)
        th[t, 7:12] = [4, g.sum(), gb.sum(), (g * gb).sum(), (g * g).sum()]
    assert abs(TR.slope(th, 7)) < 1e-12
