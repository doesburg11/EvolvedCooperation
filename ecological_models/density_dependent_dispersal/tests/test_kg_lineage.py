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


def _step4(B, n, k, m, c, shuffle, b_init, F, seed, m_z=None):
    K._seed(seed)
    b = _buf(B.shape[0], n, k, 4)
    L.step4(B, n, k, m, m if m_z is None else m_z, c, shuffle, b_init, F, b["J"], b["J2"], b["bucket"], b["bcnt"], b["bpos"], b["R"],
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


def _resident(N, n, c, seed=0):
    rng = np.random.default_rng(seed)
    B = np.zeros((N, n, 4))
    B[:, :, 0] = rng.uniform(0.2, 0.35, (N, n))
    B[:, :, 1] = rng.uniform(0.1, 0.35, (N, n))
    return B


def test_helper_cost_records():
    N, n, k, c, F = 300, 2, 100, 0.8, 30
    B, _ = L.place_founders(_resident(N, n, c), seed=1, F=F, z_h=0.4)
    Bn, rec = _step4(B, n, k, 0.0, c, False, 0.3, F, seed=2)
    assert rec[8] == pytest.approx(F * k * 0.4)     # all helper juveniles carry z = 0.4
    assert 0.0 <= rec[7] <= rec[8] and rec[7] <= rec[5] + 1e-9
    # a lone founder of z = 0.4 among a z = 0 patch-mate: zbar = 0.2 > (1 - 0.4) / 200, so all its help is costly
    assert rec[7] == pytest.approx(rec[8])


def test_place_founders_keeps_dispersal_genes():
    N, n, c, F = 25000, 2, 0.8, 250
    R = _resident(N, n, c, seed=3)
    B, patches = L.place_founders(R, seed=9, F=F, z_h=0.384)
    assert len(set(patches.tolist())) == 2 * F
    assert np.array_equal(B[:, :, :2], R[:, :, :2])
    ids = B[:, :, 3]
    assert (ids[:, 1:] == 0).all()
    assert sorted(ids[patches, 0].astype(int).tolist()) == list(range(1, 2 * F + 1))
    assert np.allclose(B[patches[:F], 0, 2], 0.384) and np.allclose(B[patches[F:], 0, 2], 0.0)
    others = np.setdiff1d(np.arange(N), patches)
    assert (B[others, :, 2] == 0).all() and (B[others, :, 3] == 0).all()
    assert (L.founder_counts(B, F) == 1).all()
    assert (R[:, :, 2:] == 0).all()                 # the resident state itself is not changed
    bad = R.copy(); bad[0, 0, 2] = 0.1
    with pytest.raises(ValueError):
        L.place_founders(bad, seed=9, F=F, z_h=0.384)


def test_burn_in_evolves_dispersal_genes_only():
    B, tr = L.burn_in(2, 0.8, G_burn=40, seed=1, total_breeders=4000)
    assert (B[:, :, 2] == 0).all() and (B[:, :, 3] == 0).all()
    assert tr.shape == (41, 4) and tr[0, 0] == pytest.approx(L.z_star(2, 0.8))
    assert np.std(B[:, :, 0]) > 0 and np.std(B[:, :, 1]) > 0     # b1, b2 mutated
    assert not np.allclose(B[:, :, 0], B[:, :, 1])                # dispersal now depends on density


def test_z_mutation_rate_separate():
    N, n, k = 200, 2, 100
    B = np.zeros((N, n, 4)); B[:, :, 0] = B[:, :, 1] = 0.3
    Bn, _ = _step4(B, n, k, 0.5, 0.8, False, 0.3, 0, seed=3, m_z=0.0)
    assert (Bn[:, :, 2] == 0).all() and not np.allclose(Bn[:, :, 0], 0.3)


def test_refill_gives_resident_without_helping():
    N, n, k, F = 50, 2, 100, 5
    B4 = np.zeros((N, n, 4)); B4[:, :, 0] = B4[:, :, 1] = 1.0; B4[:, :, 2] = 0.5
    B4[:5, 0, 3] = np.arange(1, 6)
    Bn, rec = _step4(B4, n, k, 0.0, 1.0, False, 0.3, F, seed=1)   # every disperser dies: all patches empty
    assert rec[2] == N
    assert (Bn[:, :, 2] == 0).all() and (Bn[:, :, 3] == 0).all() and np.allclose(Bn[:, :, 0], 0.3)


def test_run_lineage_smoke():
    R, _ = L.burn_in(2, 0.8, G_burn=5, seed=2, total_breeders=2000)
    out = L.run_lineage(R, 2, 0.8, G=5, seed=3, shuffle=False, F=20, z_h=0.384, snap=(2, 5))
    assert out["H"][0] == 20 and out["M"][0] == 20
    assert set(out["snaps"]) == {0, 2, 5}
    for g in (2, 5):
        assert out["snaps"][g][:20].sum() == out["H"][g] and out["snaps"][g][20:].sum() == out["M"][g]
    assert np.isnan(out["cost_h"][0]) and (out["empty"][1:] >= 0).all()


def test_run_common_start_share():
    R, _ = L.burn_in(5, 0.8, G_burn=3, seed=2, total_breeders=2000)
    sh = L.run_common(R, 5, 0.8, G=3, seed=4, z_h=0.307)
    assert sh[0] == pytest.approx(0.5) and sh.shape == (4,) and ((sh >= 0) & (sh <= 1)).all()
