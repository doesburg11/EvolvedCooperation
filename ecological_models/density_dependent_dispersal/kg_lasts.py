"""Kanwal-Gardner lasts test (../level2_lasts_kg/README.md): resident burn-ins, closed-refill generations, and
invasion / fixation trials at 1,000 breeders.

Rows carry four columns (b1, b2, z, founder id) as in `kg_lineage.py`. Test generations (`step_closed`) differ from
`kg_lineage.step4` in two registered ways: no mutation (no mutation draws at all), and the **closed refill rule**: an
empty patch at breeder selection gets n breeders, each a copy (genes and id) of a breeder drawn uniformly from the
previous generation, so no genotype or untagged breeder enters from outside and fixation is absorbing. Burn-ins use the
authors' model unchanged (`kg_model.run`, all genes mutating, the authors' refill rule).

Ids in a trial: 0 resident, 1 invader founder's lineage, 2 marker founder's lineage.
"""

from __future__ import annotations

import numpy as np
from numba import njit

from ecological_models.density_dependent_dispersal import kg_model
from ecological_models.density_dependent_dispersal.kg_lineage import NC, SHUFFLE_BUCKETS, _seed, shuffle_rows4

TOTAL = 1000            # breeders in every run of this test
G_MAX = 200_000         # trial horizon (censored beyond)
INVADERS = ("D0", "Dhalf", "M")   # "M" as invader: the Stage 0 calibration (two markers)


@njit(cache=True)
def step_closed(B, n, k, c, shuffle, J0, J2, bucket, bcnt, bpos, R, Dsp, dest, imm_cnt, imm_off, imm_idx, B_new,
                rec):
    """One generation without mutation, the authors' survival, density-dependent dispersal and breeder selection,
    and the closed refill rule. rec[0] = refilled patches."""
    N = B.shape[0]
    nk = n * k
    J = J0
    row = 0
    for i in range(N):
        for j in range(n):
            for _ in range(k):
                for g in range(NC):
                    J[row, g] = B[i, j, g]
                row += 1
    if shuffle:
        shuffle_rows4(J0, J2, N * nk, bucket, bcnt, bpos)
        J = J2
    rec[0] = 0.0
    nR = 0
    nD = 0
    R_start = np.empty(N, np.int64)
    R_cnt = np.empty(N, np.int64)
    halfk = 0.5 * k
    for i in range(N):
        base = i * nk
        s = 0.0
        for q in range(nk):
            s += J[base + q, 2]
        zbar = s / nk
        SE = 0.5 + 0.5 * np.random.random()
        L = 0
        for q in range(nk):
            zq = J[base + q, 2]
            S = 0.5 + 0.5 * (1.0 - zq) * zbar
            if np.random.random() <= S:
                if np.random.random() <= SE:
                    if L != q:
                        for g in range(NC):
                            J[base + L, g] = J[base + q, g]
                    L += 1
        P = L / n
        R_start[i] = nR
        for q in range(L):
            b1 = J[base + q, 0]
            b2 = J[base + q, 1]
            D = (P - halfk) * (b2 - b1) / halfk + b1
            r = np.random.random()
            if r <= D:
                if r <= D * (1.0 - c):
                    for g in range(NC):
                        Dsp[nD, g] = J[base + q, g]
                    nD += 1
            else:
                for g in range(NC):
                    R[nR, g] = J[base + q, g]
                nR += 1
        R_cnt[i] = nR - R_start[i]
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
        if Lp == 0:                                  # closed refill: copies of random previous-generation breeders
            rec[0] += 1.0
            for j in range(n):
                pi = np.random.randint(0, N)
                pj = np.random.randint(0, n)
                for g in range(NC):
                    B_new[i, j, g] = B[pi, pj, g]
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


def buffers(N, n, k, shuffle):
    nk = n * k
    return dict(J0=np.empty((N * nk, NC)), J2=np.empty((N * nk, NC)) if shuffle else np.empty((1, NC)),
                bucket=np.empty(N * nk if shuffle else 1, np.int32), bcnt=np.empty(SHUFFLE_BUCKETS, np.int64),
                bpos=np.empty(SHUFFLE_BUCKETS, np.int64), R=np.empty((N * nk, NC)), Dsp=np.empty((N * nk, NC)),
                dest=np.empty(N * nk, np.int64), imm_cnt=np.empty(N, np.int64), imm_off=np.empty(N, np.int64),
                imm_idx=np.empty(N * nk, np.int64), rec=np.zeros(1))


def gen(B, B_new, n, k, c, shuffle, bf):
    step_closed(B, n, k, c, shuffle, bf["J0"], bf["J2"], bf["bucket"], bf["bcnt"], bf["bpos"], bf["R"], bf["Dsp"],
                bf["dest"], bf["imm_cnt"], bf["imm_off"], bf["imm_idx"], B_new, bf["rec"])
    return bf["rec"][0]


# ---------------------------------------------------------------- residents

def burn_in(n, c, G, seed, total=TOTAL):
    """The authors' model at `total` breeders, all genes mutating (m = 0.01), authors' random start and refill rule.
    Returns (B with an id column of zeros, mean z per generation)."""
    out = kg_model.run(n, c, G=G, seed=seed, dd=True, shuffle=False, init_z="random", m=0.01, total_breeders=total)
    B3 = out["final_breeders"]
    B = np.zeros(B3.shape[:2] + (NC,))
    B[:, :, :3] = B3
    return B, np.asarray(out["z"])


def patchmate_identity(B):
    """Share of patch-mate breeder pairs with the same z value (under clonal descent this marks common ancestry)."""
    z = B[:, :, 2]
    n = z.shape[1]
    same = tot = 0
    for a in range(n):
        for b in range(a + 1, n):
            same += int((z[:, a] == z[:, b]).sum())
            tot += z.shape[0]
    return same / tot if tot else float("nan")


def reference(B_res, n, c, G, seed, k=100):
    """Stationarity reference: T arm, mutation off, no tags, G generations. Returns mean z per generation."""
    B = B_res.copy()
    B_new = np.empty_like(B)
    bf = buffers(B.shape[0], n, k, False)
    zt = np.empty(G + 1)
    zt[0] = B[:, :, 2].mean()
    _seed(seed)
    for g in range(1, G + 1):
        gen(B, B_new, n, k, c, False, bf)
        B, B_new = B_new, B
        zt[g] = B[:, :, 2].mean()
    return zt


def window_floor_ok(zt, window=1000, drop=0.05):
    """Registered floor: the mean z of every `window`-generation window (sliding, generations 1..G) stays at least the
    starting mean z (generation 0) minus `drop`. Returns (ok, lowest window mean)."""
    x = np.asarray(zt[1:], float)
    if len(x) < window:
        return True, float("nan")
    cs = np.r_[0.0, np.cumsum(x)]
    w = (cs[window:] - cs[:-window]) / window
    wmin = float(w.min())
    return bool(wmin >= zt[0] - drop - 1e-12), wmin


# ---------------------------------------------------------------- trials

def place(B_res, seed, invader):
    """Copy of the resident state with an invader founder (id 1) and a marker founder (id 2): two distinct patches
    drawn uniformly, a slot drawn uniformly in each, from a generator seeded seed + 2,000,003. Both keep the replaced
    breeder's b1, b2. Invader z: 0 (D0), half the replaced z (Dhalf), the replaced z (M: Stage 0's second marker).
    Returns (B, (patch, slot) of invader, (patch, slot) of marker)."""
    if invader not in INVADERS:
        raise ValueError(invader)
    if (B_res[:, :, 3] != 0).any():
        raise ValueError("resident state must carry id 0")
    N, n = B_res.shape[:2]
    rng = np.random.default_rng(seed + 2_000_003)
    p = rng.choice(N, size=2, replace=False)
    s = rng.integers(0, n, size=2)
    B = B_res.copy()
    zi = B[p[0], s[0], 2]
    B[p[0], s[0], 2] = 0.0 if invader == "D0" else (0.5 * zi if invader == "Dhalf" else zi)
    B[p[0], s[0], 3] = 1
    B[p[1], s[1], 3] = 2
    return B, (int(p[0]), int(s[0])), (int(p[1]), int(s[1]))


OUTCOME = {"lost": 0, "I": 1, "M": 2, "censored": 3}
T_EVERY = 100        # registered: invader and marker counts every generation up to T_EVERY
Z_EVERY = 100        # registered: untagged-resident mean z every Z_EVERY generations


def trial(B_res, n, c, shuffle, invader, seed, g_max=G_MAX, k=100):
    """One trial until both tagged lineages are lost, one holds every breeder (fixed), or g_max (censored).
    Returns dict: outcome (code of OUTCOME), end (last generation run), I and M (breeder counts at generations
    0..T_EVERY; after the trial ended the end counts are carried forward), I_end and M_end, refills (patches refilled
    during the trial), zres (untagged-resident mean z at generations 0, Z_EVERY, 2 Z_EVERY, ... up to the end; nan
    once no untagged breeder is left)."""
    B, _, _ = place(B_res, seed, invader)
    total = B.shape[0] * B.shape[1]
    B_new = np.empty_like(B)
    bf = buffers(B.shape[0], n, k, shuffle)
    It = np.zeros(T_EVERY + 1, np.int64)
    Mt = np.zeros(T_EVERY + 1, np.int64)
    It[0] = Mt[0] = 1
    zres = [float(B[:, :, 2][B[:, :, 3] == 0].mean())]
    refills = 0
    _seed(seed)
    I = M = 1
    g = 0
    outcome = "censored"
    while g < g_max:
        refills += int(gen(B, B_new, n, k, c, shuffle, bf))
        B, B_new = B_new, B
        g += 1
        ids = B[:, :, 3]
        I = int((ids == 1).sum())
        M = int((ids == 2).sum())
        if g <= T_EVERY:
            It[g], Mt[g] = I, M
        if g % Z_EVERY == 0:
            res = ids == 0
            zres.append(float(B[:, :, 2][res].mean()) if res.any() else float("nan"))
        if I == total:
            outcome = "I"
            break
        if M == total:
            outcome = "M"
            break
        if I == 0 and M == 0:
            outcome = "lost"
            break
    if g < T_EVERY:
        It[g + 1:], Mt[g + 1:] = I, M
    return dict(outcome=OUTCOME[outcome], end=g, I=It, M=Mt, I_end=I, M_end=M, refills=refills,
                zres=np.array(zres))
