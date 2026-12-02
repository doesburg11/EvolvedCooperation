"""Rung 17b tests: imitation step against an independent oracle (draw order, snapshot semantics, torus edge,
boundary cases), corruption checks, imit_p = 0 equals rung 17a2 (live and extinct), one whole transition with
imitation, runner wiring and the registered verdict."""
import numpy as np
import pytest
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import run as R
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M2

ARGS = (0.8, 0.5, 0.1, 0.02)


@njit
def _seed(s):
    np.random.seed(s)


@njit
def _next():
    return np.random.random()


@njit
def _rand():
    return np.random.random()


@njit
def _randint(k):
    return np.random.randint(0, k)


def oracle(G, Bg, E, pos, W, H, p, scale):
    """Plain-Python imitation step (pre-registration), drawing through njit wrappers from the same stream."""
    n = len(G)
    occ = {int(c): i for i, c in enumerate(pos)}
    G0, B0 = list(G), list(Bg)
    G1, B1 = list(G), list(Bg)
    att = cop = 0
    for i in range(n):
        if _rand() >= p:
            continue
        att += 1
        x, y = int(pos[i]) % W, int(pos[i]) // W
        cand = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (dx, dy) == (0, 0):
                    continue
                c = ((y + dy) % H) * W + (x + dx) % W
                if c in occ:
                    cand.append(occ[c])
        if not cand:
            continue
        j = cand[_randint(len(cand))]
        d = E[j] - E[i]
        if d > 0 and _rand() < min(1.0, d / scale):
            cop += 1
            G1[i], B1[i] = G0[j], B0[j]
    return np.array(G1), np.array(B1), att, cop


def _fixture(W, H, cells, E, seed=3):
    rng = np.random.default_rng(seed)
    n = len(cells)
    pos = np.array(cells, np.int64)
    grid = -np.ones(W * H, np.int64)
    grid[pos] = np.arange(n)
    G = rng.random(n)
    Bg = rng.random(n)
    return G, Bg, np.array(E, float), pos, grid


def _both(W, H, cells, E, p, seed):
    G, Bg, E, pos, grid = _fixture(W, H, cells, E)
    _seed(seed)
    Go, Bo, att, cop = oracle(G, Bg, E, pos, W, H, p, 4.0)
    no = _next()
    row = np.zeros(2, np.int64)
    G2, B2 = G.copy(), Bg.copy()
    _seed(seed)
    E_, pos_, grid_ = E.copy(), pos.copy(), grid.copy()
    bad = M.imitate(G2, B2, E, pos, grid, W, H, p, 4.0, row)
    nm = _next()
    assert bad == 0
    assert np.array_equal(E, E_) and np.array_equal(pos, pos_) and np.array_equal(grid, grid_)   # non-gene inputs
    assert np.array_equal(G2, Go) and np.array_equal(B2, Bo)
    assert (row[0], row[1]) == (att, cop) and nm == no
    return att, cop, G, Bg, G2, B2


# 5 x 5 torus; cell id = y * 5 + x
EDGE_CELLS = [0, 4, 20, 24, 1, 5, 12, 18]        # corners (mutual neighbours across the wrap), interior, isolated 12
EDGE_E = [0.0, 5.0, 1.0, 2.5, 3.0, 0.0, 9.0, 2.5]


@pytest.mark.parametrize("p", [1.0, 0.5, 0.2])
@pytest.mark.parametrize("seed", range(12))
def test_imitate_matches_oracle_torus_edge(p, seed):
    _both(5, 5, EDGE_CELLS, EDGE_E, p, seed)


@pytest.mark.parametrize("seed", range(20))
def test_imitate_matches_oracle_dense_random(seed):
    rng = np.random.default_rng(100 + seed)
    W, H = 7, 6
    n = int(rng.integers(5, 40))
    cells = rng.choice(W * H, n, replace=False)
    E = np.round(rng.random(n) * 6, 1)              # many ties, d >= 4 cases, zeros (newborns)
    E[rng.random(n) < 0.2] = 0.0
    _both(W, H, list(cells), list(E), float(rng.choice([1.0, 0.3])), seed)


def test_isolated_individual_draws_only_u1():
    _seed(1)
    G, Bg, E, pos, grid = _fixture(5, 5, [12], [0.0])
    row = np.zeros(2, np.int64)
    M.imitate(G, Bg, E, pos, grid, 5, 5, 1.0, 4.0, row)
    a = _next()
    _seed(1)
    _rand()
    assert a == _next() and tuple(row) == (1, 0)


def test_equal_or_lower_energy_no_second_draw():
    for E in ([2.0, 2.0], [3.0, 1.0]):              # i = 0 sees j = 1 with d = 0 or < 0 (one candidate)
        _seed(2)
        G, Bg, E_, pos, grid = _fixture(5, 5, [12, 13], E)
        row = np.zeros(2, np.int64)
        G2, B2 = G.copy(), Bg.copy()
        M.imitate(G2, B2, E_, pos, grid, 5, 5, 1.0, 4.0, row)
        a = _next()
        _seed(2)
        _rand(); _randint(1)                        # i = 0: u1, j (no u2)
        _rand(); _randint(1)                        # i = 1: u1, j
        if E[0] > E[1]:
            _rand()                                 # i = 1 has d > 0: u2
        assert a == _next()


def test_saturated_copy_and_newborn():
    G, Bg, E, pos, grid = _fixture(5, 5, [12, 13], [0.0, 4.0])     # newborn (E 0) next to d = 4 (always copies)
    row = np.zeros(2, np.int64)
    G2, B2 = G.copy(), Bg.copy()
    for s in range(30):
        _seed(s)
        G2[:], B2[:] = G, Bg
        row[:] = 0
        M.imitate(G2, B2, E, pos, grid, 5, 5, 1.0, 4.0, row)
        assert (G2[0], B2[0]) == (G[1], Bg[1]) and (G2[1], B2[1]) == (G[1], Bg[1]) and tuple(row) == (2, 1)


def test_snapshot_chain():
    # 0 <- 1 <- 2 in a row, energies rising: 0 copies 1's ORIGINAL genes even though 1 copies 2 first or later
    G, Bg, E, pos, grid = _fixture(9, 5, [20, 21, 22], [0.0, 4.0, 8.0])
    for s in range(40):
        G2, B2 = G.copy(), Bg.copy()
        row = np.zeros(2, np.int64)
        _seed(s)
        M.imitate(G2, B2, E, pos, grid, 9, 5, 1.0, 4.0, row)
        _seed(s)
        Go, Bo, _, _ = oracle(G, Bg, E, pos, 9, 5, 1.0, 4.0)
        assert np.array_equal(G2, Go) and np.array_equal(B2, Bo)
        assert G2[0] in (G[0], G[1]) and G2[1] in (G[1], G[2])   # never G[2] for individual 0 (not a neighbour)


def test_check_imitation_catches_corruption():
    G0 = np.array([0.1, 0.9, 0.5])
    B0 = np.array([0.0, 0.2, 0.4])
    pos = np.array([0, 1, 3])
    ok_src = np.array([1, -1, -1])
    G = np.array([0.9, 0.9, 0.5])
    B = np.array([0.2, 0.2, 0.4])
    assert M.check_imitation(G0, B0, G, B, ok_src, pos, 5, 5, np.array([2, 1])) == 0
    assert M.check_imitation(G0, B0, G, B, ok_src, pos, 5, 5, np.array([2, 2])) > 0          # copies miscounted
    assert M.check_imitation(G0, B0, G, B, ok_src, pos, 5, 5, np.array([0, 1])) > 0          # copies > attempts
    assert M.check_imitation(G0, B0, G, B, ok_src, pos, 5, 5, np.array([4, 1])) > 0          # attempts > n
    G_bad = G.copy(); G_bad[2] = 0.7
    assert M.check_imitation(G0, B0, G_bad, B, ok_src, pos, 5, 5, np.array([2, 1])) > 0      # non-copier changed
    B_bad = B.copy(); B_bad[0] = 0.0
    assert M.check_imitation(G0, B0, G, B_bad, ok_src, pos, 5, 5, np.array([2, 1])) > 0      # only g copied
    far = np.array([2, -1, -1])
    G3 = np.array([0.5, 0.9, 0.5]); B3 = np.array([0.4, 0.2, 0.4])
    assert M.check_imitation(G0, B0, G3, B3, far, pos, 5, 5, np.array([1, 1])) > 0           # source not adjacent


# ------------------------------------------------------------------ imit_p = 0 is rung 17a2

def _sp(mod, arm, seed, gens, W, H, F, start=(0.0, 0.2, 0.8), **kw):
    return mod.run_sp(*ARGS, 0.01, start, arm, seed, (W, H), gens=gens, n=W * H, pe=0.75, r=0.5, memory=True,
                      lam=0.5, kappa=4.0, food=F, starve=True, theta=1.0, return_state=True, ro=1, fcap=4,
                      share=True, forage=True, pdeath=0.1, catch=8, genes=True, sigma=0.05, rand_place=True, **kw)


CONFIGS = [(8, 6, 48), (8, 6, 16), (10, 10, 64), (6, 5, 8), (12, 9, 104)]


@pytest.mark.parametrize("arm", [M.TEST, M.SHUFFLED])
@pytest.mark.parametrize("W,H,F", CONFIGS)
def test_imit0_equals_rung17a2(arm, W, H, F):
    for seed in (5, 6):
        a = _sp(M2, arm, seed, 25, W, H, F)
        na = _next()
        b = _sp(M, arm, seed, 25, W, H, F, imit_p=0.0)
        nb = _next()
        assert len(b) == len(a) + 1 and not b[-1].any() and na == nb
        for x, y in zip(a, b):
            assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)


def test_imit0_equality_covers_extinction():
    ext = [_sp(M, M.TEST, s, 25, W, H, F, imit_p=0.0)[10] for (W, H, F) in CONFIGS for s in (5, 6)]
    assert any(x != -1 for x in ext) and any(x == -1 for x in ext)


def test_imitation_off_on_extinct_transition_and_after():
    for (W, H, F) in CONFIGS:
        for s in range(5, 12):
            out = _sp(M, M.TEST, s, 25, W, H, F, imit_p=0.5)
            x, im, cnt = out[10], out[-1], out[0]
            if x != -1:
                assert not im[x - 1:].any() and im[:x - 1, 0].sum() > 0
                return
    pytest.fail("no extinct fixture found")


def test_one_transition_with_imitation_against_oracle():
    W, H, F = 10, 10, 64
    for arm in (M.TEST, M.SHUFFLED):
        for seed in (11, 12, 13):
            a = _sp(M2, arm, seed, 1, W, H, F)       # rung 17a2 transition, then the oracle on its final state
            VT, Ecar, pos, grid, stock = a[17:22]
            Gf, Bf = a[-2], a[-1]
            Go, Bo, att, cop = oracle(Gf, Bf, Ecar, pos, W, H, 0.4, 4.0)
            no = _next()
            b = _sp(M, arm, seed, 1, W, H, F, imit_p=0.4)
            nb = _next()
            assert b[10] == -1 and att > 0
            assert np.array_equal(b[-3], Go) and np.array_equal(b[-2], Bo)
            assert tuple(b[-1][0]) == (att, cop) and nb == no
            row = np.zeros(6)
            M.gene_stats(Go, Bo, row)
            assert np.allclose(b[-5][1], row)       # recorded gene state is post-imitation
            assert np.array_equal(a[0], b[0])      # counts unchanged by imitation within the transition
            for x, y in zip(a[17:22], b[17:22]):    # views, carried energy, positions, grid, stock unchanged
                assert np.array_equal(np.asarray(x), np.asarray(y))


def test_run_rejects_bad_imit_p():
    with pytest.raises(ValueError):
        _sp(M, M.TEST, 1, 2, 8, 6, 48, imit_p=1.5)
    with pytest.raises(ValueError):
        _sp(M, M.TEST, 1, 2, 8, 6, 48, imit_p=float("nan"))


# ------------------------------------------------------------------ runner wiring and verdict

def test_frozen_imitation_design():
    assert R.SEEDS == tuple(range(5700, 5800)) and R.STEP == "17b" and R.START == (0.0, 0.02, 0.98)
    assert R.CONDITIONS == {"p0": (0.001, R.START, ("test",)), "p02": (0.001, R.START, ("test", "shuffled"))}
    assert R.IMIT == {"p0": 0.0, "p02": 0.2} and R.ALPHA == 0.05 and R.SH_MAX == 20 and len(R.jobs()) == 300
    assert R.WIN == (3001, 4000) and R.ENDPOINT == 0.8


def test_runner_forwards_imit_p(monkeypatch, tmp_path):
    for k, v in dict(N=60, FOOD=64, GENS=12, G_END=5, WIN=(6, 12), SEEDS=(4405,), DATA=tmp_path, GRID=(10, 6),
                     START=(0.0, 0.2, 0.8)).items():
        monkeypatch.setattr(R, k, v)
    monkeypatch.setattr(R, "CONDITIONS", {"p0": (0.001, R.START, ("test",)), "p02": (0.001, R.START, ("test",))})
    (tmp_path / "heartbeats").mkdir()
    (tmp_path / "runs").mkdir()
    on = R.run_one(("p02", "test", 4405))
    off = R.run_one(("p0", "test", 4405))
    assert on[0]["imit_p"] == 0.2 and off[0]["imit_p"] == 0.0 and on[0]["imit_attempts"] > 0
    assert off[0]["imit_attempts"] == 0 and np.asarray(off[2])[:, 80:82].sum() == 0
    assert not np.array_equal(np.asarray(on[2]), np.asarray(off[2]))
    direct = M.run(R.Q, R.O, R.E, R.A, 0.001, R.START, R.ARMS["test"], 4405, gens=12, n=60, k=R.K, b=R.B_, c=R.C_,
                   s=R.S_, pe=R.P_EMP, r=R.R_REP, memory=R.MEMORY, lam=R.LAM, kappa=R.KAPPA, food=64,
                   starve=R.STARVE, theta=R.THETA, free_space=R.FREE_SPACE, space=R.SPACE, grid=(10, 6), ro=R.RO,
                   fcap=R.FCAP, share=R.SHARE, forage=R.FORAGE, pdeath=R.PDEATH, catch=R.CATCH, genes=R.GENES,
                   sigma=R.SIGMA, rand_place=True, imit_p=0.2)
    assert np.array_equal(np.asarray(direct[0]), np.asarray(on[1]))
    assert np.array_equal(direct[-1], np.asarray(on[2])[:, 80:82])
    assert np.array_equal(direct[-5], on[3], equal_nan=True)


def _gs(meang, disc, n=4001):
    gs = np.zeros((n, 6))
    gs[:, 0] = meang
    gs[:, 2] = disc
    return gs


def test_takeover_rule():
    assert R.takeover(_gs(0.9, 0.9))
    assert not R.takeover(_gs(1.0, 0.0))                       # all unconditional: high g, no discriminators
    gs = _gs(0.9, 0.9)
    gs[3001:3400, 0] = 0.7                                     # some states below, average passes
    assert R.takeover(gs)
    gs = _gs(0.9, 0.9)
    gs[3001:3800, 0] = 0.7                                     # average fails
    assert not R.takeover(gs)
    gs = _gs(0.9, 0.9)
    gs[3500:] = np.nan                                         # extinct during the window
    assert not R.takeover(gs)
    gs = _gs(0.0, 0.0)
    gs[3001:] = [0.8, 0, 0.8, 0, 0, 0]                         # exactly at the threshold
    assert R.takeover(gs)


def _rows(A, B, C, seeds=None):
    seeds = seeds or tuple(range(5700, 5800))
    base = dict(check_mismatch=0, sanity_violations=0)
    rows = []
    for i, s in enumerate(seeds):
        rows.append(dict(base, condition="p0", arm="test", seed=s, takeover=A[i]))
        rows.append(dict(base, condition="p02", arm="test", seed=s, takeover=B[i]))
        rows.append(dict(base, condition="p02", arm="shuffled", seed=s, takeover=C[i]))
    return rows


def _ab(n_ba, n_ab, both=30, c=0):
    A = [False] * 100
    B = [False] * 100
    k = 0
    for _ in range(n_ba):
        B[k] = True; k += 1
    for _ in range(n_ab):
        A[k] = True; k += 1
    for _ in range(both):
        A[k] = B[k] = True; k += 1
    C = [i < c for i in range(100)]
    return A, B, C


def test_verdict_rules():
    v, d = R.verdict(_rows(*_ab(0, 0)))
    assert v == "NOT MET" and d["p_one_sided"] == 1.0
    v, d = R.verdict(_rows(*_ab(4, 0)))
    assert v == "NOT MET" and d["p_one_sided"] == pytest.approx(0.0625)
    v, d = R.verdict(_rows(*_ab(5, 0)))
    assert v == "MET" and d["p_one_sided"] == pytest.approx(0.03125) and d["n_BA"] == 5 and d["takeover_B"] == 35
    v, d = R.verdict(_rows(*_ab(0, 9)))
    assert v == "NOT MET" and d["n_AB"] == 9
    v, _ = R.verdict(_rows(*_ab(10, 1, c=20)))
    assert v == "MET"
    v, d = R.verdict(_rows(*_ab(10, 1, c=21)))
    assert v == "NOT MET" and d["takeover_C"] == 21
    rows = _rows(*_ab(10, 1))
    rr = list(reversed(rows))
    assert R.verdict(rr) == R.verdict(rows)                  # pairing by seed, not by order
    with pytest.raises(ValueError):
        R.verdict(rows[1:])
    with pytest.raises(ValueError):
        R.verdict(rows + [rows[0]])


def test_reported_takeover_fields():
    gs = _gs(0.5, 0.5)
    gs[700:, 0] = 0.85
    gs[1000:, 2] = 0.8
    assert R.first_state_g08(gs) == 700 and R.takeover_at(gs, 1000) and not R.takeover_at(gs, 999)
    gs[1000] = np.nan
    assert not R.takeover_at(gs, 1000) and R.first_state_g08(_gs(0.1, 0.0)) == -1


def test_validator_rejects_final_class_share_corruption(monkeypatch, tmp_path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation.tests import test_run17b as T
    rows, counts, audits = T._small(monkeypatch, tmp_path, seeds=(4405,), FOOD=64)
    k = ("p02", "test", 4405)
    gs = dict(T._GS)
    g2 = np.asarray(gs[k]).copy()
    g2[-1, 2:6] = [0.0, 1.0, 0.0, 0.0]                     # final shares changed, mean g / b and final genes kept
    gs[k] = g2
    with pytest.raises(ValueError):
        T._validate(rows, counts, audits, gs=gs)
    for fld in ("takeover_1000", "first_state_g08"):
        bad = [dict(r) for r in rows]
        i = next(i for i, r in enumerate(bad) if r["condition"] == "p02" and r["arm"] == "test")
        bad[i][fld] = (not bad[i][fld]) if fld == "takeover_1000" else bad[i][fld] + 1
        T._rejects(bad, counts, audits)


def test_validator_rejects_imitation_corruption(monkeypatch, tmp_path):
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation.tests import test_run17b as T
    rows, counts, audits = T._small(monkeypatch, tmp_path, seeds=(4405,), FOOD=64)
    T._validate(rows, counts, audits)
    for field, val in (("imit_p", 0.1), ("imit_attempts", -1), ("takeover", True), ("start_disc", 0.5)):
        bad = [dict(r) for r in rows]
        i = next(i for i, r in enumerate(bad) if r["condition"] == "p02" and r["arm"] == "test")
        bad[i][field] = (bad[i][field] + 1 if field == "imit_attempts" else val)
        if field == "takeover":
            bad[i][field] = not rows[i]["takeover"]
        T._rejects(bad, counts, audits)
    k = ("p02", "test", 4405)
    au = np.asarray(audits[k]).copy()
    au[3, 81] = au[3, 80] + 1                                   # copies > attempts
    T._rejects(rows, dict(counts), {**audits, k: au})
    k0 = ("p0", "test", 4405)
    au = np.asarray(audits[k0]).copy()
    au[3, 80] = 1                                               # imitation in a P = 0 run
    T._rejects(rows, dict(counts), {**audits, k0: au})
