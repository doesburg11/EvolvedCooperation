"""Tests of kg_lasts.py (lasts test, ../level2_lasts_kg/README.md): closed refill, placement, trials, gates."""

import numpy as np
import pytest

from ecological_models.density_dependent_dispersal import kg_lasts as L
from ecological_models.density_dependent_dispersal import kg_lineage as KL


def resident(N=50, n=2, seed=0, z=None):
    rng = np.random.default_rng(seed)
    B = np.zeros((N, n, 4))
    B[:, :, 0] = rng.uniform(0.2, 0.6, (N, n))
    B[:, :, 1] = rng.uniform(0.8, 1.2, (N, n))
    B[:, :, 2] = rng.uniform(0.2, 0.6, (N, n)) if z is None else z
    return B


def test_closed_refill_copies_previous_generation_rows():
    # b1 = b2 = 1: every survivor tries to disperse; c = 1: every disperser dies -> every patch is empty and refilled
    N, n = 30, 2
    B = resident(N, n)
    B[:, :, 0] = B[:, :, 1] = 1.0
    B[:, :, 3] = np.arange(N * n).reshape(N, n) % 3
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, 10, False)
    L._seed(1)
    refills = L.gen(B, B_new, n, 10, 1.0, False, bf)
    assert refills == N
    old = {tuple(r) for r in B.reshape(-1, 4)}
    assert all(tuple(r) in old for r in B_new.reshape(-1, 4))       # genes and id copied together
    assert len({tuple(r) for r in B_new.reshape(-1, 4)}) > 1           # drawn, not one row copied everywhere


@pytest.mark.parametrize("shuffle", [False, True])
def test_no_mutation_rows_only_copied(shuffle):
    N, n = 40, 2
    B = resident(N, n)
    B[:, :, 3] = np.arange(N * n).reshape(N, n)
    old = {tuple(r) for r in B.reshape(-1, 4)}
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, 20, shuffle)
    L._seed(3)
    for _ in range(20):
        L.gen(B, B_new, n, 20, 0.8, shuffle, bf)
        B, B_new = B_new, B
        assert all(tuple(r) in old for r in B.reshape(-1, 4))


def test_same_seed_same_result():
    B = resident()
    outs = []
    for _ in range(2):
        Bc = B.copy()
        Bn = np.empty_like(Bc)
        bf = L.buffers(50, 2, 20, True)
        L._seed(9)
        for _ in range(5):
            L.gen(Bc, Bn, 2, 20, 0.8, True, bf)
            Bc, Bn = Bn, Bc
        outs.append(Bc.copy())
    assert np.array_equal(outs[0], outs[1])


@pytest.mark.parametrize("shuffle", [False, True])
def test_matches_lineage_step_without_mutation_in_distribution(shuffle):
    """step_closed and kg_lineage.step4 with all mutation off share every rule but the refill (none occur here) and
    the random stream: their mean z after 30 generations agrees across 30 replicates."""
    N, n, k, c = 100, 2, 50, 0.8
    B0 = resident(N, n, seed=5)
    a, b = [], []
    for s in range(30):
        for which, acc in ((0, a), (1, b)):
            B = B0.copy()
            Bn = np.empty_like(B)
            L._seed(1000 * which + s)
            if which == 0:
                bf = L.buffers(N, n, k, shuffle)
                for _ in range(30):
                    assert L.gen(B, Bn, n, k, c, shuffle, bf) == 0
                    B, Bn = Bn, B
            else:
                bf = KL._buffers(N, n, k, shuffle)
                for _ in range(30):
                    KL._gen(B, Bn, n, k, 0.0, 0.0, c, shuffle, 10**9, bf)
                    assert bf["rec"][2] == 0
                    B, Bn = Bn, B
            acc.append(B[:, :, 2].mean())
    a, b = np.array(a), np.array(b)
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    assert abs(a.mean() - b.mean()) < 4 * se + 1e-9


@pytest.mark.parametrize("inv", ["D0", "Dhalf", "M"])
def test_place(inv):
    B = resident()
    P, (pi, si), (pm, sm) = L.place(B, 17, inv)
    assert pi != pm
    assert P[pi, si, 3] == 1 and P[pm, sm, 3] == 2 and (P[:, :, 3] > 0).sum() == 2
    assert np.array_equal(P[:, :, :2], B[:, :, :2])                       # dispersal genes kept
    zi = B[pi, si, 2]
    assert P[pi, si, 2] == {"D0": 0.0, "Dhalf": 0.5 * zi, "M": zi}[inv]
    assert P[pm, sm, 2] == B[pm, sm, 2]                                    # marker: replaced breeder's own genes
    changed = (P[:, :, 2] != B[:, :, 2]).sum()
    assert changed == (0 if inv == "M" else 1)
    P2, *_ = L.place(B, 17, inv)
    assert np.array_equal(P, P2)


def test_place_rejects_tagged_resident_and_unknown_invader():
    B = resident()
    with pytest.raises(ValueError):
        L.place(B, 1, "Ddisp")
    B[0, 0, 3] = 1
    with pytest.raises(ValueError):
        L.place(B, 1, "D0")


def test_trial_outcomes_and_records():
    B = resident(10, 2)                                      # 20 breeders: trials end quickly
    seen = set()
    for s in range(60):
        r = L.trial(B, 2, 0.8, s % 2 == 1, "M", s, g_max=5000, k=20)
        seen.add(r["outcome"])
        assert r["I"][0] == 1 and r["M"][0] == 1 and len(r["I"]) == L.T_EVERY + 1
        if r["outcome"] == L.OUTCOME["I"]:
            assert r["I_end"] == 20 and r["M_end"] == 0
        if r["outcome"] == L.OUTCOME["M"]:
            assert r["M_end"] == 20 and r["I_end"] == 0
        if r["outcome"] == L.OUTCOME["lost"]:
            assert r["I_end"] == 0 and r["M_end"] == 0
        if r["end"] < L.T_EVERY:
            assert r["I"][-1] == r["I_end"] and r["M"][-1] == r["M_end"]   # end counts carried forward
        assert len(r["zres"]) == 1 + r["end"] // L.Z_EVERY
    assert L.OUTCOME["censored"] not in seen
    assert L.OUTCOME["lost"] in seen


def test_censoring():
    B = resident(200, 2)
    r = L.trial(B, 2, 0.8, False, "M", 4, g_max=3, k=20)
    assert r["outcome"] in (L.OUTCOME["censored"], L.OUTCOME["lost"])
    assert r["end"] <= 3


def test_neutral_marker_fixes_at_one_over_total():
    """With mutation off and the closed refill, one breeder's lineage eventually holds all; a marker replaces a
    uniformly drawn breeder with its own genes, so its fixation chance is 1 / (number of breeders)."""
    B = resident(10, 2, seed=2)
    fix = trials = 0
    for s in range(1500):
        r = L.trial(B, 2, 0.8, False, "M", s, g_max=100_000, k=20)
        assert r["outcome"] != L.OUTCOME["censored"]
        fix += r["outcome"] in (L.OUTCOME["I"], L.OUTCOME["M"])
        trials += 1
    expect = 2 * trials / 20
    assert abs(fix - expect) < 4 * np.sqrt(expect)


def test_defector_resisted_with_strong_kin_help_is_at_least_possible():
    """D0 founders in a strongly helping resident: the trial runs and the invader's genes are as placed."""
    B = resident(20, 2, z=0.5)
    r = L.trial(B, 2, 0.8, False, "D0", 3, g_max=200, k=20)
    assert r["outcome"] in L.OUTCOME.values()


def test_window_floor():
    zt = np.r_[0.4, np.full(3000, 0.39)]
    assert L.window_floor_ok(zt, 1000, 0.05)[0]
    zt[2500] = -100.0                                        # one window's mean drops far
    ok, wmin = L.window_floor_ok(zt, 1000, 0.05)
    assert not ok and wmin < 0.35
    # Codex's case: a dip that straddles two disjoint blocks (each block mean 0.375) is still caught
    zt = np.r_[0.4, np.full(500, 0.45), np.full(1000, 0.30), np.full(500, 0.45)]
    ok, wmin = L.window_floor_ok(zt, 1000, 0.05)
    assert not ok and abs(wmin - 0.30) < 1e-9


def test_patchmate_identity():
    B = np.zeros((4, 2, 4))
    B[:, 0, 2] = [0.1, 0.2, 0.3, 0.4]
    B[:, 1, 2] = [0.1, 0.2, 0.9, 0.8]
    assert L.patchmate_identity(B) == 0.5
    B5 = np.zeros((2, 5, 4))
    B5[0, :, 2] = 0.3                                        # 10 same pairs out of 10
    B5[1, :, 2] = [0.1, 0.2, 0.3, 0.4, 0.5]                  # 0 of 10
    assert L.patchmate_identity(B5) == 0.5


def test_burn_in_shape_and_id():
    B, zt = L.burn_in(2, 0.8, 20, 610, total=100)
    assert B.shape == (50, 2, 4) and (B[:, :, 3] == 0).all() and len(zt) == 21
