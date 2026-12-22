"""Tests for the indirect-reciprocity level-1 test (level1.py, run_level1.py)."""

import numpy as np
import pytest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import run_level1 as RL


def test_start_shares_round_to_registered_counts():
    assert round(V.START_A[2] * V.N) == 308 and round(V.START_A[0] * V.N) == 6
    assert V.N - round(V.START_A[2] * V.N) - round(V.START_A[0] * V.N) == 6


@pytest.mark.parametrize("calib", [False, True])
def test_arises_trial_is_deterministic_and_well_formed(calib):
    r1 = V.run_arises("T", 123, calib=calib, g_max=600)
    r2 = V.run_arises("T", 123, calib=calib, g_max=600)
    for k in ("outcome", "t_end", "sizes", "mean_g", "n_end"):
        assert r1[k] == r2[k]
    RL.validate_trial(dict(r1, t_end=r1["t_end"]) if r1["outcome"] != "censored" else dict(r1, t_end=V.G_MAX))
    assert set(r1["sizes"]) == {str(t) for t in V.T_GROWTH}


@pytest.mark.parametrize("seed", [5, 6, 7])
@pytest.mark.parametrize("chunk", [1, 3, 37])
def test_arises_trial_does_not_depend_on_chunk_size(seed, chunk):
    a = V.run_arises("T", seed, g_max=900, chunk=250)
    b = V.run_arises("T", seed, g_max=900, chunk=chunk)      # chunk 1: every state is a chunk boundary
    for k in ("outcome", "t_end", "sizes", "mean_g", "n_end"):
        assert a[k] == b[k]


def test_arises_long_trial_crosses_chunks_and_freezes_sizes():
    """A neutral trial that resolves after state 50 (found by search over a fixed seed range)."""
    for seed in range(200, 400):
        a = V.run_arises("T", seed, calib=True, g_max=2000, chunk=250)
        if a["outcome"] in ("inv_fix", "mark_fix") and a["t_end"] > 50:
            break
    else:
        pytest.skip("no late resolution in the seed range")
    b = V.run_arises("T", seed, calib=True, g_max=2000, chunk=7)
    for k in ("outcome", "t_end", "sizes", "mean_g", "n_end"):
        assert a[k] == b[k]
    later = [t for t in V.T_GROWTH if t > a["t_end"]]
    frozen = {tuple(a["sizes"][str(t)]) for t in later}
    assert len(frozen) <= 1
    if later:
        d, m, n = frozen.pop()
        assert n == a["n_end"] and (d == n if a["outcome"] == "inv_fix" else m == n)


def test_calibration_start_has_no_helpers():
    out = V.M.run_sp(V.R17.Q, V.R17.O, V.R17.E, V.R17.A, 0.0, V.START_A, 0, 1, V.GRID, markers=True,
                     disc_defect=True, **V.L._kw(1))
    assert np.asarray(out[17])[0, 0] == 0.0
    out = V.M.run_sp(V.R17.Q, V.R17.O, V.R17.E, V.R17.A, 0.0, V.START_A, 0, 1, V.GRID, markers=True,
                     **V.L._kw(1))
    assert abs(np.asarray(out[17])[0, 0] - 6 / 320) < 1e-12           # only the 6 discriminators have g = 1


@pytest.fixture(scope="module")
def state():
    out = V.M.run_sp(V.R17.Q, V.R17.O, V.R17.E, V.R17.A, V.MU, V.START_C, 0, 3, V.GRID, return_state=True,
                     **V.L._kw(30))
    st = V.L.state_of(out)
    return (0, 0) + st[2:]


@pytest.mark.parametrize("kind", ["D0", "Dhalf"])
def test_immigrate_moves_one_individual_into_its_block(state, kind):
    na, nc, VT, Ecar, pos, grid, stock, G, Bg = state
    G = G.copy()
    G[:] = np.linspace(0.2, 1.0, len(G))
    st = (na, nc, VT, Ecar, pos, grid, stock, G, Bg)
    new, r = V.immigrate(st, kind, np.random.default_rng(1))
    na2, nc2, VT2, E2, pos2, grid2, st2, G2, B2 = new
    k = 0 if kind == "D0" else 0
    assert (na2, nc2) == ((1, 0) if kind == "D0" else (0, 1))
    order = np.array([r] + [i for i in range(len(G)) if i != r])
    assert np.array_equal(VT2, VT[np.ix_(order, order)]) and np.array_equal(pos2, pos[order])
    assert np.array_equal(E2, Ecar[order]) and np.array_equal(G2[1:], G[order][1:])
    assert (G2[k], B2[k]) == V.L.invader_genes(kind, G[r], Bg[r])
    V.M.check_init(na2, nc2, VT2, E2, pos2, grid2, st2, G2, B2, V.N)
    # a second immigrant of the other kind joins the other block; an immigrant replaced later leaves its block
    other = "Dhalf" if kind == "D0" else "D0"
    new2, r2 = V.immigrate(new, other, np.random.default_rng(2))
    assert new2[0] + new2[1] == (2 if r2 != 0 else 1)
    V.M.check_init(*new2[:2], *new2[2:], V.N)


def test_immigrate_replacing_a_tagged_individual(state):
    na, nc, VT, Ecar, pos, grid, stock, G, Bg = state
    G, Bg = np.linspace(0.1, 0.9, len(G)), np.linspace(0.05, 0.6, len(G))
    st = (2, 1, VT, Ecar, pos, grid, stock, G, Bg)

    class Fixed:
        def __init__(self, r):
            self.r = r

        def integers(self, lo, hi):
            return self.r
    new, r = V.immigrate(st, "Dhalf", Fixed(1))              # replace the second D0-lineage individual
    assert (new[0], new[1]) == (1, 2) and r == 1
    order = np.array([0, 2, 1] + list(range(3, len(G))))
    assert np.array_equal(new[4], pos[order]) and np.array_equal(new[2], VT[np.ix_(order, order)])
    assert (new[7][2], new[8][2]) == (0.5 * G[1], 0.5 * Bg[1])
    assert np.array_equal(new[7][:2], G[[0, 2]]) and np.array_equal(new[8][3:], Bg[3:])
    new2, _ = V.immigrate(st, "D0", Fixed(2))                # replace the Dhalf-lineage individual by a D0
    assert (new2[0], new2[1]) == (3, 0) and (new2[7][2], new2[8][2]) == (0.0, 0.0)
    V.M.check_init(*new2[:2], *new2[2:], V.N)


def test_level1_run_immigrants_alternate_and_tags_start_empty():
    r = V.run_level1("T", 11, states=1000, every=200)
    assert [k for _, k, _ in r["imm"]] == ["D0", "Dhalf", "D0", "Dhalf"]
    assert [t for t, _, _ in r["imm"]] == [200, 400, 600, 800]
    rows = r["rows"]
    assert rows.shape == (10, 10) and (rows[:2, 7:9] == 0).all()
    assert len(r["mean_g"]) == 1000 and not np.isnan(r["mean_g"]).any()
    assert r["imm"][0][2] == 0.0
    r2 = V.run_level1("T", 11, states=1000, every=200)
    assert np.array_equal(r["mean_g"], r2["mean_g"]) and np.array_equal(rows, r2["rows"])


def test_window_means():
    x = np.arange(3000, dtype=float)
    w = V.window_means(x)
    assert len(w) == 2001 and w[0] == x[:1000].mean() and w[-1] == x[-1000:].mean()


def test_ratio_helpers():
    sd, sm = np.array([2.0, 0.0, 3.0, 0.0]), np.array([1.0, 0.0, 0.0, 4.0])
    assert np.array_equal(RL.ratio_vals(sd, sm, 0.0), [2.0, 0.0, np.inf, 0.0])
    assert np.array_equal(RL.ratio_vals(sd, sm, np.inf), [2.0, np.inf, np.inf, 0.0])
    sT = (np.array([2.0, 0.0, 1.0, 1.0, 1.0]), np.array([1.0, 0.0, 0.0, 1.0, 1.0]))
    sX = (np.array([1.0, 1.0, 1.0, 0.0, 0.0]), np.array([1.0, 1.0, 0.0, 1.0, 0.0]))
    # 2/1 over 1/1; 0/0 undefined; inf/inf; 1 over 0 (R_X = 0); 1 over 0/0 undefined
    assert np.array_equal(RL.ratio_of_ratios(sT, sX), [2.0, 0.0, 0.0, np.inf, 0.0])


def _fake_run(tmp_path, g, extinct_at=-1, name="T_1.npz"):
    rows = np.zeros((len(g) // 100, 10))
    p = tmp_path / name
    np.savez_compressed(p, mean_g=np.asarray(g, np.float32), rows=rows, imm=np.zeros((0, 3)), extinct_at=extinct_at,
                        cpu_s=1.0, code_sha=RL.code_sha())
    return p


def test_run_summary_rise_and_hold(tmp_path):
    n = 20_000
    g = np.full(n, 0.9)
    g[:500] = 0.02
    s = RL.run_summary(_fake_run(tmp_path, g))
    assert s["risen"] and s["holds"]
    g2 = g.copy()
    g2[12_000:13_200] = 0.0                     # a dip long enough to pull w below 0.5
    s2 = RL.run_summary(_fake_run(tmp_path, g2, name="T_2.npz"))
    assert s2["risen"] and not s2["holds"] and s2["dips"] == 1
    g3 = np.full(n, 0.02)
    g3[5_500:] = 0.9                            # rises only after RISE_BY
    s3 = RL.run_summary(_fake_run(tmp_path, g3, name="T_3.npz"))
    assert not s3["risen"] and not s3["holds"]
    g4 = g.copy()
    g4[-100:] = 0.0                             # terminal check
    assert not RL.run_summary(_fake_run(tmp_path, g4, name="T_4.npz"))["holds"]
    s5 = RL.run_summary(_fake_run(tmp_path, g, extinct_at=7000, name="T_5.npz"))
    assert s5["extinct"] and not s5["holds"]


def test_summarise_counts_a_rise_before_extinction_and_the_boundary():
    n = 20_000
    rows = np.zeros((n // 100, 10))
    g = np.full(n, 0.9)
    g[7000:] = np.nan                                       # died out at state 7,000 after rising
    s = RL.summarise(g, 7000, rows, 1.0)
    assert s["extinct"] and s["risen"] and not s["holds"]
    g2 = np.full(n, 0.0)
    g2[4000:5000] = 0.6                                     # w(5000) = 0.6: risen exactly at the boundary
    s2 = RL.summarise(g2, -1, rows, 1.0)
    assert s2["risen"]
    g3 = np.full(n, 0.0)
    g3[4001:5001] = 0.5005                                  # w(5000) = 0.49999, w(5001) = 0.5005
    assert not RL.summarise(g3, -1, rows, 1.0)["risen"]


def _r(holds, risen=True, extinct=False, last=0.9):
    return dict(holds=holds, risen=risen, extinct=extinct, last5000=last)


def test_c_criteria_count_failed_risen_runs():
    X = [_r(False, False, last=0.01)] * 200
    T = [_r(True)] * 10 + [_r(False, True, True, float("nan"))] * 190      # rose, then died out
    c = RL.c_criteria(T, X)
    assert c["risen"] == 200 and not c["criteria"][next(k for k in c["criteria"] if k.startswith("(L1)"))]
    T2 = [_r(True)] * 19 + [_r(False)] + [_r(False, False)] * 180
    c2 = RL.c_criteria(T2, X)
    assert c2["verdict"] == "passed" and c2["strict_reading_share_T_hold"] == 19 / 200
    T3 = [_r(True)] * 9 + [_r(False, False)] * 191
    assert RL.c_criteria(T3, X)["verdict"].startswith("failed: (L1)")
    X4 = [_r(False, False, last=0.01)] * 179 + [_r(False, False, True, float("nan"))] * 21
    assert "(L2)" in RL.c_criteria(T2, X4)["verdict"]


def test_label():
    b = dict(dilemma="yes")
    assert RL.label_of(dict(verdict="passed"), b, dict(verdict="passed")).startswith("level 1 at 320 cells")
    assert RL.label_of(dict(verdict="passed"), b, dict(verdict="failed: (L1)")).startswith("level 2 at 320 cells (lasts passed (2026-12-22), arises passed")
    assert "arises" not in RL.label_of(dict(verdict="failed: (a)"), b, dict(verdict="passed"))


def test_part_b_functions_run():
    m = V.run_mixed(1, states=20)
    assert 0.0 <= m["share"] <= 1.0
    p = V.run_pure("C", 1, states=600)
    assert p["mean_n"] > 0
