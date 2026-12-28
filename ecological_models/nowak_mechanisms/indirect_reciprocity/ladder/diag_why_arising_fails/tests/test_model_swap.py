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


def test_swapmatch_default_identity_and_validation():
    assert same(run(MS, pswap=1.0, swapmatch=False), run(MS, pswap=1.0))     # default path unchanged
    a, b = run(MS, pswap=1.0, swapmatch=True, genes=True), run(MS, pswap=1.0, swapmatch=True, genes=True)
    assert same(a, b)
    assert not same(a, run(MS, pswap=1.0, genes=True))
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, swapmatch=True, genes=False, gens=5)


def test_swap_cells_matched_partner():
    # blocks: indices 0-3 (block 0), 4-6 (block 1), 7-9 (block 2); lo1 = 4, lo2 = 7
    KG = np.array([0.1, 0.5, 0.11, 0.11, 0.3, 0.9, 0.3, 0.2, 0.2, 0.2])
    KB = np.zeros(10)
    hits = {}
    for k in range(2000):
        pos = np.arange(10, dtype=np.int64)
        grid = np.arange(10, dtype=np.int64)
        MS._seed(k)
        ns, sk = MS.swap_cells_matched(pos, grid, np.array([0], np.int64), 1, 10, 1.0, KG, KB, 4, 7)
        assert ns == 1 and sk == 0
        p = int(np.flatnonzero(pos == 0)[0])
        hits[p] = hits.get(p, 0) + 1
    assert set(hits) == {2, 3} and abs(hits[2] / 2000 - 0.5) < 0.05          # nearest genes, same block, ties uniform
    pos = np.arange(10, dtype=np.int64)
    grid = np.arange(10, dtype=np.int64)
    MS._seed(0)
    ns, sk = MS.swap_cells_matched(pos, grid, np.array([4], np.int64), 1, 10, 1.0, KG, KB, 4, 7)
    assert ns == 1 and int(np.flatnonzero(pos == 4)[0]) == 6                 # block 1: exact match 6, not 5
    # a block with one member: no swap
    pos = np.arange(5, dtype=np.int64)
    grid = np.arange(5, dtype=np.int64)
    ns, sk = MS.swap_cells_matched(pos, grid, np.array([4], np.int64), 1, 5, 1.0, np.zeros(5), np.zeros(5), 2, 4)
    assert ns == 0 and sk == 1 and np.array_equal(pos, np.arange(5))


def test_swapmatch_keeps_population_valid():
    out = run(MS, pswap=1.0, swapmatch=True, genes=True, gens=600)
    pos = np.asarray(L.state_of(out)[4])
    assert len(np.unique(pos)) == len(pos)


def test_swstat_counters_wiring():
    # counters draw nothing (same run with and without them); the matched swap keeps every cell's strategy block and
    # nearly every gene key while moving individuals about as far as the random swap (checks the key routing too)
    st = {}
    for m in (False, True):
        st[m] = np.zeros(7)
        assert same(run(MS, pswap=1.0, swapmatch=m, gens=600, swstat=st[m]), run(MS, pswap=1.0, swapmatch=m, gens=600))
    r, mt = st[False], st[True]
    assert r[4] > 0 and mt[4] == 0                                     # strategy map: mixed by S1, kept by M1
    assert mt[5] < r[5] / 20 and mt[6] < r[6] / 20                     # gene keys nearly kept by M1
    assert abs(mt[2] / mt[1] - r[2] / r[1]) < 1.0                      # mean move about the same
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, gens=5, swstat=np.zeros(3))


def test_copy_off_identity_and_validation():
    # imit_p 0: the copy flag is refused; imit_p > 0 with neutral copying changes the run, reproducibly
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, gens=5, imit_neutral=True)
    a = run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_neutral=True)
    b = run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_neutral=True)
    assert same(a, b)
    assert not same(a, run(MS, pswap=1.0, gens=300))
    assert not same(a, run(MS, pswap=1.0, gens=300, imit_p=1.0))


def test_neutral_imitate_copies_every_attempt_with_a_neighbour():
    W, H = 8, 8
    rng = np.random.default_rng(0)
    cells = rng.choice(W * H, 30, replace=False).astype(np.int64)
    grid = -np.ones(W * H, np.int64)
    grid[cells] = np.arange(30)
    G = rng.random(30)
    Bg = rng.random(30)
    En = np.full(30, 5.0)                           # equal energy: rung 17b's rule would copy nobody
    row = np.zeros(2, np.int64)
    assert MS.imitate(G.copy(), Bg.copy(), En, cells, grid, W, H, 1.0, 4.0, row, False) == 0 and row[1] == 0
    nb = np.empty(8, np.int64)
    with_nb = sum(any(grid[nb[u]] >= 0 for u in range(MS.neighbours(cells[i], W, H, nb))) for i in range(30))
    row = np.zeros(2, np.int64)
    G2, B2 = G.copy(), Bg.copy()
    assert MS.imitate(G2, B2, En, cells, grid, W, H, 1.0, 4.0, row, True) == 0
    assert row[0] == 30 and row[1] == with_nb


def test_imit_sig_validation_and_reproducible():
    # set "pre": refused without copying, with neutral copying or an unknown name; "post" is the default path; the
    # other signals change the run, reproducibly
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, gens=5, imit_sig="pre")
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, gens=5, imit_p=1.0, imit_neutral=True, imit_sig="income")
    with pytest.raises(ValueError):
        run(MS, pswap=1.0, gens=5, imit_p=1.0, imit_sig="store")
    post = run(MS, pswap=1.0, gens=300, imit_p=1.0)
    assert same(post, run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_sig="post"))
    a = run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_sig="pre")
    i = run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_sig="income")
    assert same(a, run(MS, pswap=1.0, gens=300, imit_p=1.0, imit_sig="pre"))
    assert not same(a, post) and not same(i, post) and not same(a, i)


@pytest.mark.parametrize("sig", ["pre", "income"])
def test_imit_sig_signal(monkeypatch, sig):
    # independent of the in-run check: the energy handed to imitate is, for each survivor, Erep of its old slot
    # ("pre") or Erep minus lam times its carried energy before play ("income"); 0 for newborns; and Erep differs from
    # the kept energy by kappa per funded birth
    rec = {}
    gen0, remap0, imit0 = MS.generation_sp, MS.remap_sp, MS.imitate

    def w_gen(*args):
        ecar_before = np.array(args[20])                 # carried energy before play, captured before the call
        out = gen0(*args)
        assert np.array_equal(ecar_before, args[20])      # generation_sp does not change it
        rec["Erep"], rec["funded"], rec["Ecar"] = np.array(args[21]), np.array(args[26][2]), ecar_before
        rec["lam"] = float(args[19])
        return out

    def w_remap(*args):
        out = remap0(*args)
        rec["s_old"], rec["s_new"], rec["Ecar_new"] = np.array(args[13]), np.array(args[14]), np.array(args[11])
        return out

    checked = [0, 0, 0]

    def w_imit(G, Bg, E_, *rest):
        S_old, S_new = rec["s_old"], rec["s_new"]
        want = rec["Erep"][S_old] - (rec["lam"] * rec["Ecar"][S_old] if sig == "income" else 0.0)
        assert np.array_equal(E_[S_new], want)
        newborn = np.ones(len(E_), bool)
        newborn[S_new] = False
        assert (E_[newborn] == 0.0).all()
        assert np.allclose(rec["Erep"][S_old] - rec["Ecar_new"][S_new], 4.0 * rec["funded"][S_old])
        checked[0] += 1
        checked[1] += int((rec["funded"][S_old] > 0).sum())
        checked[2] += int((rec["Ecar"][S_old] > 0).sum())
        return imit0(G, Bg, E_, *rest)

    monkeypatch.setattr(MS, "generation_sp", w_gen)
    monkeypatch.setattr(MS, "remap_sp", w_remap)
    monkeypatch.setattr(MS, "imitate", w_imit)
    a = run(MS, pswap=1.0, gens=200, imit_p=1.0, imit_sig=sig)
    monkeypatch.undo()
    assert rec["lam"] == 0.5 and checked[0] > 100 and checked[1] > 0 and checked[2] > 0
    assert same(a, run(MS, pswap=1.0, gens=200, imit_p=1.0, imit_sig=sig))   # the wrappers changed nothing
