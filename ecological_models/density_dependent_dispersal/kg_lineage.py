"""Lineage-tagged Kanwal-Gardner model for the level-3 "arises" test (../level3_arises/README.md, Part A).

`kg_model.step` with a fourth column on every juvenile and breeder row: the founder id (0 resident, 1..F helper
founders, F+1..2F marker founders). The id is copied to offspring unchanged and moves with the row through the
shuffle (X arm), survival, dispersal and breeder selection. Every random draw is made in the same order as in
`kg_model.step`, so on the same seed the first three columns follow `kg_model` exactly as long as no empty patch is
refilled (`tests/test_kg_lineage.py` checks this for the T and X paths).

Differences from `kg_model.run`, all fixed for this test (no switches):
  * separate mutation rates for b1, b2 (m) and z (m_z); the mutation draws are always made (random stream);
  * an empty-patch refill keeps its random draw for z (stream) but sets z = 0 and founder id 0, and is counted;
  * density-dependent dispersal (the authors' rule) only;
  * burn-in (`burn_in`, review finding 1): from every breeder z = 0, b1 = b2 = z*(n, c), id 0, G_BURN generations with
    b1 and b2 mutating at the authors' rate (M_BURN_B) and z not mutating (stays 0), so the dispersal genes evolve
    under the authors' density-dependent rule in a population without helping. Shuffling juveniles changes nothing
    when z = 0 everywhere, so one burn-in per cell serves both arms;
  * test runs (`run_lineage`): start from the cell's burn-in state with all mutation off; F helper founders (z = z_h)
    and F marker founders (z = 0) take over the z and id of breeder slot 0 in 2F distinct patches drawn uniformly
    without replacement from a separate generator (seed + 2_000_003), keeping that breeder's b1 and b2: the first F
    drawn patches get the helpers, the next F the markers.
"""

from __future__ import annotations

import numpy as np
from numba import njit

from ecological_models.density_dependent_dispersal.kg_model import SHUFFLE_BUCKETS, _seed

NC = 4   # columns: b1, b2, z, founder id

M_OFF = 0.0       # mutation rate of all genes in test runs
M_BURN_B = 0.01   # burn-in: authors' rate for b1 and b2; z does not mutate


@njit(cache=True)
def shuffle_rows4(J0, J2, total, bucket, bcnt, bpos):
    """`kg_model.shuffle_rows` for 4-column rows: the same draws in the same order, so the same permutation."""
    NB = bcnt.shape[0]
    for q in range(NB):
        bcnt[q] = 0
    for a in range(total):
        bk = np.random.randint(0, NB)
        bucket[a] = bk
        bcnt[bk] += 1
    acc = 0
    for q in range(NB):
        bpos[q] = acc
        acc += bcnt[q]
    for a in range(total):
        bk = bucket[a]
        p = bpos[bk]
        bpos[bk] = p + 1
        for g in range(NC):
            J2[p, g] = J0[a, g]
    hi = 0
    for q in range(NB):
        lo = hi
        hi = lo + bcnt[q]
        for a in range(hi - lo - 1, 0, -1):
            b = np.random.randint(0, a + 1)
            for g in range(NC):
                t = J2[lo + a, g]
                J2[lo + a, g] = J2[lo + b, g]
                J2[lo + b, g] = t


@njit(cache=True)
def step4(B, n, k, m, m_z, c, shuffle, b_init, F, J0, J2, bucket, bcnt, bpos, R, Dsp, dest, imm_cnt, imm_off,
          imm_idx, B_new, rec):
    """One generation, as kg_model.step with dd = True, on 4-column rows; m is the mutation rate of b1 and b2 and m_z
    that of z (kg_model uses one rate m for all three). rec as kg_model.step (rec[0..6]),
    plus rec[7] = sum of z over HELPER-founder juveniles (ids 1..F) whose own z lowers their own survival
    (net direct cost, the rule of rec[5]) and rec[8] = sum of z over helper-founder juveniles."""
    N = B.shape[0]
    nk = n * k
    half = m / 2.0
    J = J0
    row = 0
    for i in range(N):
        for j in range(n):
            b1 = B[i, j, 0]
            b2 = B[i, j, 1]
            z = B[i, j, 2]
            fid = B[i, j, 3]
            for _ in range(k):
                o1 = b1
                r0 = np.random.random()
                if r0 <= half:
                    o1 = b1 - 0.05
                elif r0 <= m:
                    o1 = b1 + 0.05
                o2 = b2
                r1 = np.random.random()
                if r1 <= half:
                    o2 = b2 - 0.05
                elif r1 <= m:
                    o2 = b2 + 0.05
                oz = z
                if np.random.random() <= m_z:
                    oz = np.random.random()
                J[row, 0] = o1
                J[row, 1] = o2
                J[row, 2] = oz
                J[row, 3] = fid
                row += 1
    if shuffle:
        shuffle_rows4(J0, J2, N * nk, bucket, bcnt, bpos)
        J = J2
    nR = 0
    nD = 0
    for t in range(9):
        rec[t] = 0.0
    R_start = np.empty(N, np.int64)
    R_cnt = np.empty(N, np.int64)
    halfk = 0.5 * k
    for i in range(N):
        base = i * nk
        s = 0.0
        for q in range(nk):
            s += J[base + q, 2]
        zbar = s / nk
        rec[6] += s
        SE = 0.5 + 0.5 * np.random.random()
        L = 0
        for q in range(nk):
            zq = J[base + q, 2]
            fq = J[base + q, 3]
            helper = fq >= 1.0 and fq <= F
            if zbar * nk > 1.0 - zq:
                rec[5] += zq
                if helper:
                    rec[7] += zq
            if helper:
                rec[8] += zq
            S = 0.5 + 0.5 * (1.0 - zq) * zbar
            if np.random.random() <= S:
                if np.random.random() <= SE:
                    if L != q:
                        for g in range(NC):
                            J[base + L, g] = J[base + q, g]
                    L += 1
        rec[3] += L
        P = L / n
        R_start[i] = nR
        dcount = 0
        for q in range(L):
            b1 = J[base + q, 0]
            b2 = J[base + q, 1]
            D = (P - halfk) * (b2 - b1) / halfk + b1
            r = np.random.random()
            if r <= D:
                dcount += 1
                if r <= D * (1.0 - c):
                    for g in range(NC):
                        Dsp[nD, g] = J[base + q, g]
                    nD += 1
            else:
                for g in range(NC):
                    R[nR, g] = J[base + q, g]
                nR += 1
        R_cnt[i] = nR - R_start[i]
        if L > 0:
            rec[0] += dcount / L
            rec[1] += 1.0
    rec[4] = nD
    for i in range(N):
        imm_cnt[i] = 0
    for d in range(nD):
        p = np.random.randint(0, N)
        dest[d] = p
        imm_cnt[p] += 1
    acc = 0
    for i in range(N):
        imm_off[i] = acc
        acc += imm_cnt[i]
    for i in range(N):
        imm_cnt[i] = 0
    for d in range(nD):
        p = dest[d]
        imm_idx[imm_off[p] + imm_cnt[p]] = d
        imm_cnt[p] += 1
    chosen = np.empty(n, np.int64)
    for i in range(N):
        Rc = R_cnt[i]
        Ic = imm_cnt[i]
        Lp = Rc + Ic
        if Lp == 0:
            rec[2] += 1.0
            for j in range(n):
                B_new[i, j, 0] = b_init
                B_new[i, j, 1] = b_init
                np.random.random()           # kg_model's draw for the refill z, kept for the stream
                B_new[i, j, 2] = 0.0         # this test: a refill is a resident without helping
                B_new[i, j, 3] = 0.0
            continue
        if Lp < n:
            for j in range(n):
                chosen[j] = np.random.randint(0, Lp)
        else:
            got = 0
            while got < n:
                p = np.random.randint(0, Lp)
                dup = False
                for t in range(got):
                    if chosen[t] == p:
                        dup = True
                        break
                if not dup:
                    chosen[got] = p
                    got += 1
        for j in range(n):
            p = chosen[j]
            if p < Rc:
                src = R_start[i] + p
                for g in range(NC):
                    B_new[i, j, g] = R[src, g]
            else:
                src = imm_idx[imm_off[i] + p - Rc]
                for g in range(NC):
                    B_new[i, j, g] = Dsp[src, g]


def z_star(n, c):
    return 2 / (1 + 2 * c * n + np.sqrt(1 + 4 * n * (n - 1) * (c ** 2)))


def _buffers(N, n, k, shuffle):
    nk = n * k
    return dict(J=np.empty((N * nk, NC)), J2=np.empty((N * nk, NC)) if shuffle else np.empty((1, NC)),
                bucket=np.empty(N * nk if shuffle else 1, np.int32), bcnt=np.empty(SHUFFLE_BUCKETS, np.int64),
                bpos=np.empty(SHUFFLE_BUCKETS, np.int64), R=np.empty((N * nk, NC)), Dsp=np.empty((N * nk, NC)),
                dest=np.empty(N * nk, np.int64), imm_cnt=np.empty(N, np.int64), imm_off=np.empty(N, np.int64),
                imm_idx=np.empty(N * nk, np.int64), rec=np.zeros(9))


def _gen(B, B_new, n, k, m, m_z, c, shuffle, F, bf):
    step4(B, n, k, m, m_z, c, shuffle, z_star(n, c), F, bf["J"], bf["J2"], bf["bucket"], bf["bcnt"], bf["bpos"],
          bf["R"], bf["Dsp"], bf["dest"], bf["imm_cnt"], bf["imm_off"], bf["imm_idx"], B_new, bf["rec"])


def burn_in(n, c, G_burn, seed, k=100, total_breeders=50000, progress=None):
    """Residents without helping: z = 0, ids 0, b1 = b2 = z*(n, c) at the start; b1 and b2 mutate at M_BURN_B, z never.
    Returns (B, trace) with trace (G_burn + 1, 4): mean b1, mean b2, mean dispersal attempts / survivors, refills."""
    N = int(total_breeders / n)
    B = np.zeros((N, n, NC))
    B[:, :, 0] = z_star(n, c)
    B[:, :, 1] = z_star(n, c)
    B_new = np.empty_like(B)
    bf = _buffers(N, n, k, False)
    trace = np.full((G_burn + 1, 4), np.nan)
    trace[0, :2] = B[:, :, 0].mean(), B[:, :, 1].mean()
    _seed(seed)
    for g in range(1, G_burn + 1):
        _gen(B, B_new, n, k, M_BURN_B, 0.0, c, False, 0, bf)
        B, B_new = B_new, B
        r = bf["rec"]
        trace[g] = B[:, :, 0].mean(), B[:, :, 1].mean(), r[0] / r[1] if r[1] > 0 else np.nan, r[2]
        if progress is not None:
            progress(g)
    if (B[:, :, 2] != 0).any() or (B[:, :, 3] != 0).any():
        raise RuntimeError("burn-in: z or ids changed")
    return B, trace


def place_founders(B_res, seed, F, z_h):
    """Copy of the resident state with F helper founders (ids 1..F, z = z_h) and F marker founders (ids F+1..2F,
    z = 0) in breeder slot 0 of 2F distinct uniformly drawn patches; b1 and b2 stay the replaced breeder's.
    Returns (B, patches)."""
    N = B_res.shape[0]
    if 2 * F > N:
        raise ValueError("more founders than patches")
    if (B_res[:, :, 2] != 0).any() or (B_res[:, :, 3] != 0).any():
        raise ValueError("resident state must have z = 0 and ids 0")
    B = B_res.copy()
    patches = np.random.default_rng(seed + 2_000_003).choice(N, size=2 * F, replace=False)
    for f in range(2 * F):
        B[patches[f], 0, 2] = z_h if f < F else 0.0
        B[patches[f], 0, 3] = f + 1
    return B, patches


def founder_counts(B, F):
    """Number of breeders descending from each founder id 1..2F (index 0 = id 1)."""
    ids = B[:, :, 3].astype(np.int64).ravel()
    return np.bincount(ids, minlength=2 * F + 1)[1:2 * F + 1]


def run_lineage(B_res, n, c, G, seed, shuffle, F, z_h, snap=(25, 50, 100, 200), k=100, progress=None):
    """One test run from the resident state B_res (burn-in), all mutation off. Returns dict: H, M (breeders of helper /
    marker founders per generation, length G + 1), cost_h, total_h (helper juveniles' net-cost z sum and z sum),
    empty (refills), zmean (mean z of breeders), snaps {t: per-founder counts (2F,)} for t in (0,) + snap."""
    B, _ = place_founders(B_res, seed, F, z_h)
    B_new = np.empty_like(B)
    bf = _buffers(B.shape[0], n, k, shuffle)
    out = {name: np.full(G + 1, np.nan) for name in ("H", "M", "cost_h", "total_h", "empty", "zmean")}
    snaps = {}

    def record(g, Bx):
        cnt = founder_counts(Bx, F)
        out["H"][g] = cnt[:F].sum()
        out["M"][g] = cnt[F:].sum()
        out["zmean"][g] = Bx[:, :, 2].mean()
        if g == 0 or g in snap:
            snaps[g] = cnt

    record(0, B)
    _seed(seed)
    for g in range(1, G + 1):
        _gen(B, B_new, n, k, M_OFF, M_OFF, c, shuffle, F, bf)
        B, B_new = B_new, B
        r = bf["rec"]
        out["cost_h"][g] = r[7]
        out["total_h"][g] = r[8]
        out["empty"][g] = r[2]
        record(g, B)
        if progress is not None:
            progress(g)
    out["snaps"] = snaps
    return out


def run_common(B_res, n, c, G, seed, z_h, frac=0.5):
    """Dilemma measure (review finding 2): X arm (relatedness removed), helpers COMMON: a share frac of all breeders,
    drawn uniformly (generator seed + 3_000_017), become helpers (z = z_h, id 1); all mutation off. Returns the helper
    share of breeders per generation (length G + 1)."""
    B = B_res.copy()
    N, n_ = B.shape[0], B.shape[1]
    flat = np.random.default_rng(seed + 3_000_017).choice(N * n_, size=int(round(frac * N * n_)), replace=False)
    B.reshape(-1, NC)[flat, 2] = z_h
    B.reshape(-1, NC)[flat, 3] = 1
    B_new = np.empty_like(B)
    bf = _buffers(N, n, 100, True)
    share = np.full(G + 1, np.nan)
    share[0] = (B[:, :, 3] == 1).mean()
    _seed(seed)
    for g in range(1, G + 1):
        _gen(B, B_new, n, 100, M_OFF, M_OFF, c, True, 1, bf)
        B, B_new = B_new, B
        share[g] = (B[:, :, 3] == 1).mean()
    return share
