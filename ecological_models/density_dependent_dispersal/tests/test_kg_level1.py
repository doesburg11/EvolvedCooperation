"""Tests of kg_level1.py (level-1 test, ../level1_kg/README.md): helper placement, trials, the mutating closed-refill
kernel, immigration and the Part C measures."""

import numpy as np
import pytest

from ecological_models.density_dependent_dispersal import kg_lasts as L
from ecological_models.density_dependent_dispersal import kg_level1 as K1
from ecological_models.density_dependent_dispersal import kg_lineage as KL


def resident0(N=50, n=2, seed=0):
    """A resident state without helping: z = 0, ids 0, varied dispersal genes."""
    rng = np.random.default_rng(seed)
    B = np.zeros((N, n, 4))
    B[:, :, 0] = rng.uniform(0.2, 0.4, (N, n))
    B[:, :, 1] = rng.uniform(0.8, 1.0, (N, n))
    return B


def test_place_helper_follows_lasts_rule():
    B0 = resident0()
    B, h, m = K1.place_helper(B0, 7, 0.384)
    _, i, mk = L.place(B0, 7, "M")
    assert (h, m) == (i, mk)                                        # same patches and slots as kg_lasts.place
    assert h[0] != m[0]
    assert B[h][2] == 0.384 and B[h][3] == 1 and B[m][2] == 0.0 and B[m][3] == 2
    assert B[h][0] == B0[h][0] and B[h][1] == B0[h][1]              # keeps the replaced breeder's dispersal genes
    assert (B[:, :, 3] != 0).sum() == 2 and (B[:, :, 2] != 0).sum() == 1


def test_place_helper_rejects_helping_residents():
    B0 = resident0()
    B0[0, 0, 2] = 0.1
    with pytest.raises(ValueError):
        K1.place_helper(B0, 1, 0.3)


@pytest.mark.parametrize("shuffle", [False, True])
def test_stage0_trial_equals_lasts_trial(shuffle):
    B0 = resident0(N=40)
    a = K1.trial(B0, 2, 0.8, shuffle, "M", 11, g_max=3000, k=20)
    b = L.trial(B0, 2, 0.8, shuffle, "M", 11, g_max=3000, k=20)
    for key in ("outcome", "end", "I_end", "M_end", "refills"):
        assert a[key] == b[key]
    assert np.array_equal(a["I"], b["I"]) and np.array_equal(a["M"], b["M"])


def test_helper_trial_runs_and_ends():
    B0 = resident0(N=40)
    r = K1.trial(B0, 2, 0.8, False, "H", 3, z_h=0.384, g_max=5000, k=20)
    assert r["outcome"] in (0, 1, 2, 3) and r["I"][0] == 1 and r["M"][0] == 1
    if r["outcome"] == 1:
        assert r["I_end"] == 80


def test_mut_kernel_equals_step4_without_refills():
    """With no empty patch, the Part C kernel draws as kg_lineage.step4 with m = m_z (authors' order)."""
    N, n, k = 30, 2, 20
    B = resident0(N, n, 2)
    B[:, :, 2] = np.random.default_rng(3).uniform(0, 0.5, (N, n))
    B[:, :, 3] = np.arange(N * n).reshape(N, n) % 4
    Ba, Bb = B.copy(), B.copy()
    for shuffle in (False, True):
        bf = L.buffers(N, n, k, shuffle)
        bf4 = KL._buffers(N, n, k, shuffle)
        for g in range(5):
            Na, Nb = np.empty_like(Ba), np.empty_like(Bb)
            L._seed(100 + g)
            ref = K1.gen_mut(Ba, Na, n, k, 0.01, 0.8, shuffle, bf)
            L._seed(100 + g)
            KL._gen(Bb, Nb, n, k, 0.01, 0.01, 0.8, shuffle, 0, bf4)
            assert ref == 0 and bf4["rec"][2] == 0                   # no refill in this check
            assert np.array_equal(Na, Nb)
            Ba, Bb = Na, Nb


def test_mut_kernel_mutation_rates():
    N, n, k = 100, 2, 100
    B = resident0(N, n)
    B[:, :, 0] = 0.0                                                 # nobody disperses: offspring stay in their patch
    B[:, :, 1] = 0.0
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, k, False)
    L._seed(5)
    J = bf["J0"]
    K1.gen_mut(B, B_new, n, k, 0.2, 0.8, False, bf)
    # juveniles (before survival) are overwritten in place; check the breeders instead: z mutants appear at ~ m
    zs = B_new[:, :, 2]
    assert 0.1 < (zs != 0).mean() < 0.3
    steps = np.unique(np.round(B_new[:, :, 0] - 0.0, 10))
    assert set(steps) <= {-0.05, 0.0, 0.05}
    assert J.shape[1] == 4


def test_immigration_and_segments():
    N, n, G = 40, 2, 800
    B0 = resident0(N, n)
    st = K1.start_state(B0, G)
    st1, rec1 = K1.run_segment(st, n, 0.8, False, 9, 0, 400, G, m=0.0, k=20)
    patches, slots = K1.immigration_plan(N, n, 9, G)
    assert st1["g"] == 400 and len(rec1["z"]) == 400 and len(rec1["rec_g"]) == 4
    # generation 400 ended with immigrant 2 (Dhalf: half the replaced z, here 0)
    assert st1["B"][patches[1], slots[1], 3] == 2 and st1["B"][patches[1], slots[1], 2] == 0.0
    assert st1["last_seen"][2] == 400 and st1["last_seen"][1] >= 200
    assert (st1["last_seen"][3:] == -1).all()
    # segments are deterministic and restartable from the saved state
    st1b, rec1b = K1.run_segment(K1.start_state(B0, G), n, 0.8, False, 9, 0, 400, G, m=0.0, k=20)
    assert np.array_equal(st1["B"], st1b["B"]) and np.array_equal(rec1["z"], rec1b["z"])
    st2, rec2 = K1.run_segment(st1, n, 0.8, False, 9, 1, 400, G, m=0.0, k=20)
    assert st2["g"] == 800 and rec2["rec_g"][0] == 500
    with pytest.raises(ValueError):
        K1.run_segment(st1, n, 0.8, False, 9, 0, 400, G)            # wrong segment for the state


def test_dhalf_immigrant_halves_replaced_z():
    B = resident0(10, 2)
    B[3, 1, 2] = 0.4
    K1.immigrate(B, 2, 3, 1)
    assert B[3, 1, 2] == 0.2 and B[3, 1, 3] == 2 and B[3, 1, 0] == resident0(10, 2)[3, 1, 0]
    K1.immigrate(B, 3, 3, 1)
    assert B[3, 1, 2] == 0.0 and B[3, 1, 3] == 3


def test_arms_share_immigration_plan():
    a = K1.immigration_plan(500, 2, 800, 200_000)
    b = K1.immigration_plan(500, 2, 800, 200_000)
    assert np.array_equal(a[0], b[0]) and len(a[0]) == 1000


def test_holds_and_breaches():
    z = np.r_[0.0, np.full(10_000, 0.3)]
    ok, wmin, term = K1.holds(z, 0.24, g_from=5_000)
    assert ok and abs(wmin - 0.3) < 1e-12 and abs(term - 0.3) < 1e-12
    z2 = z.copy()
    z2[-50:] = 0.0                                                   # late collapse: smoothed w stays above, terminal not
    ok2, wmin2, term2 = K1.holds(z2, 0.24, g_from=5_000)
    assert wmin2 > 0.24 and term2 < 0.24 and not ok2
    z3 = z.copy()
    z3[6_000:7_500] = 0.1
    assert not K1.holds(z3, 0.24)[0]
    assert K1.breached_by(z3, 0.24, 8_000) and not K1.breached_by(z3, 0.24, 6_100)
    d = K1.dips(z3, 0.24)
    assert len(d) == 1 and d[0][2]                                   # one dip, recovered within 5,000 generations
    z4 = z.copy()
    z4[3_000:4_000] = 0.0                                            # before generation 5,000: not counted
    assert K1.holds(z4, 0.24)[0]


def test_mut_kernel_closed_refill_copies_previous_breeders():
    """b1 = b2 = 2 (dispersal certain even after a -0.05 mutation step) and c = 1: every survivor disperses and dies,
    every patch is refilled with copies (genes and id) of previous-generation breeders, also with mutation on
    (refills copy breeders, not mutated juveniles)."""
    N, n = 30, 2
    B = resident0(N, n)
    B[:, :, 0] = B[:, :, 1] = 2.0
    B[:, :, 2] = np.linspace(0, 0.5, N * n).reshape(N, n)
    B[:, :, 3] = np.arange(N * n).reshape(N, n)
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, 10, False)
    L._seed(4)
    assert K1.gen_mut(B, B_new, n, 10, 0.5, 1.0, False, bf) == N
    old = {tuple(r) for r in B.reshape(-1, 4)}
    assert all(tuple(r) in old for r in B_new.reshape(-1, 4))


def test_ids_survive_mutation():
    N, n, k = 40, 2, 20
    B = resident0(N, n)
    B[:, :, 3] = 7.0
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, k, False)
    L._seed(2)
    K1.gen_mut(B, B_new, n, k, 1.0, 0.8, False, bf)                 # every juvenile mutates
    assert (B_new[:, :, 3] == 7.0).all() and (B_new[:, :, 2] != 0).all()


def test_run_common_closed():
    B0 = resident0(40, 2)
    share, refills = K1.run_common_closed(B0, 2, 0.8, 30, 700, 0.384, k=20)
    assert share[0] == 0.5 and len(share) == 31 and 0 <= share[-1] <= 1 and refills >= 0
    share2, _ = K1.run_common_closed(B0, 2, 0.8, 30, 700, 0.384, k=20)
    assert np.array_equal(share, share2)
