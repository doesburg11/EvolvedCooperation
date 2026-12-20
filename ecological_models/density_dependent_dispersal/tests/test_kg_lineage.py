"""Tests for the lineage-tagged Kanwal-Gardner model (kg_lineage.py, ../level3_arises/README.md Part A)."""

import numpy as np
import pytest

from ecological_models.density_dependent_dispersal import kg_lineage as L
from ecological_models.density_dependent_dispersal import kg_model as K


def _buf(N, n, k, nc):
    nk = n * k
    return dict(J=np.empty((N * nk, nc)), J2=np.empty((N * nk, nc)), bucket=np.empty(N * nk, np.int32),
                bcnt=np.empty(K.SHUFFLE_BUCKETS, np.int64), bpos=np.empty(K.SHUFFLE_BUCKETS, np.int64),
                R=np.empty((N * nk, nc)), Dsp=np.empty((N * nk, nc)), dest=np.empty(N * nk, np.int64),
                imm_cnt=np.empty(N, np.int64), imm_off=np.empty(N, np.int64), imm_idx=np.empty(N * nk, np.int64),
                B_new=np.empty((N, n, nc)), rec=np.zeros(9 if nc == 4 else 7))


def _step3(B, n, k, m, c, shuffle, b_init, seed):
    K._seed(seed)
    b = _buf(B.shape[0], n, k, 3)
    K.step(B, n, k, m, c, True, shuffle, b_init, b["J"], b["J2"], b["bucket"], b["bcnt"], b["bpos"], b["R"],
           b["Dsp"], b["dest"], b["imm_cnt"], b["imm_off"], b["imm_idx"], b["B_new"], b["rec"])
    return b["B_new"], b["rec"]


def _step4(B, n, k, m, c, shuffle, b_init, F, seed):
    K._seed(seed)
    b = _buf(B.shape[0], n, k, 4)
    L.step4(B, n, k, m, c, shuffle, b_init, F, b["J"], b["J2"], b["bucket"], b["bcnt"], b["bpos"], b["R"],
            b["Dsp"], b["dest"], b["imm_cnt"], b["imm_off"], b["imm_idx"], b["B_new"], b["rec"])
    return b["B_new"], b["rec"]


def _random_state(N, n, F, seed):
    rng = np.random.default_rng(seed)
    B4 = np.zeros((N, n, 4))
    B4[:, :, 0] = rng.uniform(0.1, 0.4, (N, n))
    B4[:, :, 1] = rng.uniform(0.1, 0.4, (N, n))
    B4[:, :, 2] = rng.random((N, n))
    B4[:, :, 3] = rng.integers(0, 2 * F + 1, (N, n))
    return B4


@pytest.mark.parametrize("shuffle", [False, True])
@pytest.mark.parametrize("m", [0.0, 0.01])
def test_first_three_columns_follow_kg_model(shuffle, m):
    N, n, k, c, F = 300, 2, 100, 0.8, 20
    B4 = _random_state(N, n, F, 3)
    B4n, rec4 = _step4(B4, n, k, m, c, shuffle, 0.3, F, seed=11)
    B3n, rec3 = _step3(np.ascontiguousarray(B4[:, :, :3]), n, k, m, c, shuffle, 0.3, seed=11)
    assert rec3[2] == 0 and rec4[2] == 0
    assert np.array_equal(B4n[:, :, :3], B3n)
    assert np.array_equal(rec4[:7], rec3)


@pytest.mark.parametrize("shuffle", [False, True])
def test_stream_after_step_identical(shuffle):
    N, n, k, c, F = 200, 5, 100, 0.8, 10
    B4 = _random_state(N, n, F, 4)
    _step4(B4, n, k, 0.0, c, shuffle, 0.3, F, seed=5)
    a = K_next()
    _step3(np.ascontiguousarray(B4[:, :, :3]), n, k, 0.0, c, shuffle, 0.3, seed=5)
    b = K_next()
    assert a == b


def K_next():
    from numba import njit

    @njit
    def nxt():
        return np.random.random()
    return nxt()


def test_ids_travel_with_their_rows_through_shuffle_and_selection():
    # every founder has its own z value; after a step every breeder's (z, id) pair must be a founder's pair
    N, n, k, c, F = 400, 2, 100, 0.8, 50
    B4 = np.zeros((N, n, 4)); B4[:, :, 0] = B4[:, :, 1] = 0.3
    for f in range(2 * F):
        B4[f, 0, 2] = 0.001 * (f + 1); B4[f, 0, 3] = f + 1
    for shuffle in (False, True):
        Bn, rec = _step4(B4, n, k, 0.0, c, shuffle, 0.3, F, seed=7)
        assert rec[2] == 0
        ids = Bn[:, :, 3].ravel(); zs = Bn[:, :, 2].ravel()
        assert np.allclose(zs[ids == 0], 0.0)
        tagged = ids > 0
        assert np.allclose(zs[tagged], 0.001 * ids[tagged])


def test_helper_cost_records():
    N, n, k, c, F = 300, 2, 100, 0.8, 30
    B, _ = L.initial_breeders(n, c, seed=1, F=F, z_h=0.4, total_breeders=N * n)
    Bn, rec = _step4(B, n, k, 0.0, c, False, 0.3, F, seed=2)
    assert rec[8] == pytest.approx(F * k * 0.4)     # all helper juveniles carry z = 0.4
    assert 0.0 <= rec[7] <= rec[8] and rec[7] <= rec[5] + 1e-9
    # a lone founder of z = 0.4 among a z = 0 patch-mate: zbar = 0.2 > (1 - 0.4) / 200, so all its help is costly
    assert rec[7] == pytest.approx(rec[8])


def test_initial_breeders_placement():
    n, c, F = 2, 0.8, 250
    B, patches = L.initial_breeders(n, c, seed=9, F=F, z_h=0.384)
    N = 25000
    assert B.shape == (N, n, 4) and len(set(patches.tolist())) == 2 * F
    assert np.allclose(B[:, :, 0], L.z_star(n, c)) and np.allclose(B[:, :, 1], L.z_star(n, c))
    ids = B[:, :, 3]
    assert (ids[:, 1:] == 0).all()
    assert sorted(ids[patches, 0].astype(int).tolist()) == list(range(1, 2 * F + 1))
    assert np.allclose(B[patches[:F], 0, 2], 0.384) and np.allclose(B[patches[F:], 0, 2], 0.0)
    others = np.setdiff1d(np.arange(N), patches)
    assert (B[others, :, 2] == 0).all() and (B[others, :, 3] == 0).all()
    counts = L.founder_counts(B, F)
    assert (counts == 1).all()


def test_refill_gives_resident_without_helping():
    N, n, k, F = 50, 2, 100, 5
    B4 = np.zeros((N, n, 4)); B4[:, :, 0] = B4[:, :, 1] = 1.0; B4[:, :, 2] = 0.5
    B4[:5, 0, 3] = np.arange(1, 6)
    Bn, rec = _step4(B4, n, k, 0.0, 1.0, False, 0.3, F, seed=1)   # every disperser dies: all patches empty
    assert rec[2] == N
    assert (Bn[:, :, 2] == 0).all() and (Bn[:, :, 3] == 0).all() and np.allclose(Bn[:, :, 0], 0.3)


def test_run_lineage_smoke():
    out = L.run_lineage(2, 0.8, G=5, seed=3, shuffle=False, F=20, z_h=0.384, snap=(2, 5), total_breeders=2000)
    assert out["H"][0] == 20 and out["M"][0] == 20
    assert set(out["snaps"]) == {0, 2, 5}
    for g in (2, 5):
        assert out["snaps"][g][:20].sum() == out["H"][g] and out["snaps"][g][20:].sum() == out["M"][g]
    assert np.isnan(out["cost_h"][0]) and (out["empty"][1:] >= 0).all()
