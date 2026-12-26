"""model_swap.py: pswap = 0 reproduces rung 20a's model exactly; pswap > 0 changes the run, reproducibly; validation."""
import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import model as M20
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung20a_team_hunt import team_run as TR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails import model_swap as MS

L, R17 = E.L, E.R17


def kw(g, **x):
    k = L._kw(g, b=3.0)
    k.update(x)
    return k


def run(M, seed=3, gens=400, **x):
    return M.run_sp(R17.Q, R17.O, R17.E, R17.A, E.MU, (0.1, 0.8, 0.1), 0, seed, E.GRID, return_state=True,
                    **kw(gens, **x))


def same(a, b):
    return len(a) == len(b) and all(np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True) for x, y in zip(a, b))


@pytest.mark.parametrize("extra", [dict(), dict(pdisp=0.3), dict(team=TR.TEAM)])
def test_identity_at_pswap0(extra):
    assert same(run(MS, pswap=0.0, **extra), run(M20, **extra))


def test_swap_changes_run_reproducibly():
    a, b = run(MS, pswap=1.0), run(MS, pswap=1.0)
    assert same(a, b)
    assert not same(a, run(MS, pswap=0.0))


def test_swap_keeps_population_valid():
    out = run(MS, pswap=1.0, gens=600)
    st = L.state_of(out)
    pos = np.asarray(st[4])
    assert len(np.unique(pos)) == len(pos)       # one individual per cell (the model also checks its grid)


def test_validation():
    for bad in (-0.1, 1.1, float("nan")):
        with pytest.raises(ValueError):
            run(MS, pswap=bad, gens=5)


def _layout(rng, cap=60, n=30, m_off=10):
    cells = rng.choice(cap, n, replace=False)
    pos = cells.astype(np.int64)
    grid = -np.ones(cap, np.int64)
    grid[pos] = np.arange(n)
    porder = rng.choice(n, m_off, replace=False).astype(np.int64)    # the newborns, in placement order
    return pos, grid, porder


def test_swap_cells_direct():
    rng = np.random.default_rng(0)
    moved_survivor = 0
    for k in range(300):
        pos, grid, porder = _layout(rng)
        n, m_off = len(pos), len(porder)
        before = pos.copy()
        MS._seed(k)
        assert MS.swap_cells(pos, grid, porder, m_off, n, 0.0) == 0      # pswap 0: nothing moves
        assert np.array_equal(pos, before)
        MS._seed(k)
        ns = MS.swap_cells(pos, grid, porder, m_off, n, 1.0)
        assert ns == m_off                                               # pswap 1: every newborn swaps once
        assert sorted(pos) == sorted(before)                             # occupied cells unchanged
        assert all(grid[pos[i]] == i for i in range(n)) and (grid >= 0).sum() == n
        nb = set(porder.tolist())
        moved = [i for i in range(n) if pos[i] != before[i]]
        moved_survivor += sum(i not in nb for i in moved)
        # with a single newborn, its partner is one other individual, never itself
        pos1, grid1, por1 = _layout(rng, m_off=1)
        b1 = pos1.copy()
        MS._seed(1000 + k)
        MS.swap_cells(pos1, grid1, por1, 1, len(pos1), 1.0)
        changed = np.flatnonzero(pos1 != b1)
        assert len(changed) == 2 and por1[0] in changed
        partner = int(changed[changed != por1[0]][0])
        assert partner != por1[0]
    assert moved_survivor > 0                                            # survivors can be drawn as partners


def test_swap_partner_uniform_over_others():
    # one newborn (index 0) among n = 5: partner frequencies about uniform over indices 1..4
    counts = np.zeros(5)
    for k in range(4000):
        pos = np.arange(5, dtype=np.int64)
        grid = np.arange(5, dtype=np.int64)
        MS._seed(k)
        MS.swap_cells(pos, grid, np.array([0], np.int64), 1, 5, 1.0)
        counts[int(np.flatnonzero(pos == 0)[0])] += 1                    # who now holds cell 0 is the partner
    assert counts[0] == 0 and np.all(np.abs(counts[1:] / 4000 - 0.25) < 0.03)


def test_swap_partner_can_be_another_newborn():
    # individuals 0 and 1 are newborns, 2 a survivor; only newborn 0 is processed (m_off = 1): its partner is drawn
    # from {1, 2}, so newborn 1 must be drawn about half the time (a survivor-only draw would never pick it)
    hits = 0
    for k in range(2000):
        pos = np.arange(3, dtype=np.int64)
        grid = np.arange(3, dtype=np.int64)
        MS._seed(k)
        MS.swap_cells(pos, grid, np.array([0, 1], np.int64), 1, 3, 1.0)
        hits += int(pos[1] == 0)
    assert abs(hits / 2000 - 0.5) < 0.05
