"""Kanwal-Gardner level-1 test at 1,000 breeders (../level1_kg/README.md): helper-founder trials (Part A), the dilemma
measure (Part B, `kg_lineage.run_common`) and the run with invaders arising (Part C).

Rows carry four columns (b1, b2, z, id) as in `kg_lineage.py`. Every test run uses the closed refill rule of
`kg_lasts.step_closed`: an empty patch gets n copies of breeders drawn uniformly from the previous generation.

Part A: `kg_lasts.step_closed` (no mutation). Ids: 0 resident, 1 helper founder's lineage, 2 marker founder's lineage.
Stage 0 (two markers) uses `kg_lasts.place(..., "M")`, so its trials equal `kg_lasts.trial(..., "M", ...)`.

Part C: `step_mut_closed` = `kg_lasts.step_closed` plus the authors' mutation draws (as in `kg_model.step` /
`kg_lineage.step4`: b1 and b2 by -/+0.05 with probability m/2 each, z redrawn from U(0, 1) with probability m). Every
IMM_EVERY generations, after breeder selection, one breeder (patch and slot drawn uniformly from a separate generator)
is replaced by a named invader, D0 and Dhalf alternating (the first is D0). Immigrant number q (1, 2, ...) carries id q,
kept by its descendants also after their z mutates; odd ids are D0, even ids Dhalf. Placements depend only on the run
seed, so the T and X runs of a seed get the same immigration times and places.
"""

from __future__ import annotations

import numpy as np
from numba import njit

from ecological_models.density_dependent_dispersal import kg_lasts as L
from ecological_models.density_dependent_dispersal.kg_lineage import NC, _seed, shuffle_rows4

TOTAL = L.TOTAL           # 1,000 breeders
G_MAX = L.G_MAX           # Part A trial horizon
T_EVERY = L.T_EVERY       # helper and marker counts every generation up to 100
IMM_EVERY = 200           # Part C: one named invader every 200 generations, from generation 200
REC_EVERY = 100           # Part C: distribution records every 100 generations
LOW_Z = 0.05              # Part C: "defector" band for the record (z below 0.05)
DECILES = np.linspace(0.1, 0.9, 9)


# ---------------------------------------------------------------- Part A

def place_helper(B_res, seed, z_h):
    """Copy of a resident state without helping, with a helper founder (id 1, z = z_h) and a marker founder (id 2,
    z unchanged = 0), by the rule of `kg_lasts.place`: two distinct patches drawn uniformly, a slot drawn uniformly in
    each, generator seed + 2,000,003; both keep the replaced breeder's b1, b2. Returns (B, helper slot, marker slot)."""
    if (B_res[:, :, 3] != 0).any() or (B_res[:, :, 2] != 0).any():
        raise ValueError("resident state must have z = 0 and ids 0")
    N, n = B_res.shape[:2]
    rng = np.random.default_rng(seed + 2_000_003)
    p = rng.choice(N, size=2, replace=False)
    s = rng.integers(0, n, size=2)
    B = B_res.copy()
    B[p[0], s[0], 2] = z_h
    B[p[0], s[0], 3] = 1
    B[p[1], s[1], 3] = 2
    return B, (int(p[0]), int(s[0])), (int(p[1]), int(s[1]))


def run_placed(B, n, c, shuffle, seed, g_max=G_MAX, k=100):
    """The trial loop of `kg_lasts.trial` on an already placed state (ids 1 and 2). Returns the same dict:
    outcome (kg_lasts.OUTCOME: 0 lost, 1 id 1 fixed, 2 id 2 fixed, 3 censored), end, I and M (counts of ids 1 and 2 at
    generations 0..T_EVERY, end counts carried forward), I_end, M_end, refills, zres (mean z of id-0 breeders every
    Z_EVERY generations)."""
    total = B.shape[0] * B.shape[1]
    B_new = np.empty_like(B)
    bf = L.buffers(B.shape[0], n, k, shuffle)
    It = np.zeros(T_EVERY + 1, np.int64)
    Mt = np.zeros(T_EVERY + 1, np.int64)
    It[0] = int((B[:, :, 3] == 1).sum())
    Mt[0] = int((B[:, :, 3] == 2).sum())
    zres = [float(B[:, :, 2][B[:, :, 3] == 0].mean())]
    refills = 0
    _seed(seed)
    I, M = int(It[0]), int(Mt[0])
    g = 0
    outcome = "censored"
    while g < g_max:
        refills += int(L.gen(B, B_new, n, k, c, shuffle, bf))
        B, B_new = B_new, B
        g += 1
        ids = B[:, :, 3]
        I = int((ids == 1).sum())
        M = int((ids == 2).sum())
        if g <= T_EVERY:
            It[g], Mt[g] = I, M
        if g % L.Z_EVERY == 0:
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
    return dict(outcome=L.OUTCOME[outcome], end=g, I=It, M=Mt, I_end=I, M_end=M, refills=refills,
                zres=np.array(zres))


def trial(B_res, n, c, shuffle, kind, seed, z_h=None, g_max=G_MAX, k=100):
    """Part A trial ("H": helper founder z_h and a marker) or Stage 0 trial ("M": two markers, kg_lasts' placement)."""
    if kind == "H":
        B, _, _ = place_helper(B_res, seed, z_h)
    elif kind == "M":
        B, _, _ = L.place(B_res, seed, "M")
    else:
        raise ValueError(kind)
    return run_placed(B, n, c, shuffle, seed, g_max=g_max, k=k)


# ---------------------------------------------------------------- Part C

@njit(cache=True)
def step_mut_closed(B, n, k, m, c, shuffle, J0, J2, bucket, bcnt, bpos, R, Dsp, dest, imm_cnt, imm_off, imm_idx,
                    B_new, rec):
    """`kg_lasts.step_closed` with the authors' mutation in reproduction (draw order of `kg_model.step`).
    rec[0] = refilled patches."""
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
                if np.random.random() <= m:
                    oz = np.random.random()
                J[row, 0] = o1
                J[row, 1] = o2
                J[row, 2] = oz
                J[row, 3] = fid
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
        Lc = 0
        for q in range(nk):
            zq = J[base + q, 2]
            S = 0.5 + 0.5 * (1.0 - zq) * zbar
            if np.random.random() <= S:
                if np.random.random() <= SE:
                    if Lc != q:
                        for g in range(NC):
                            J[base + Lc, g] = J[base + q, g]
                    Lc += 1
        P = Lc / n
        R_start[i] = nR
        for q in range(Lc):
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


def gen_mut(B, B_new, n, k, m, c, shuffle, bf):
    step_mut_closed(B, n, k, m, c, shuffle, bf["J0"], bf["J2"], bf["bucket"], bf["bcnt"], bf["bpos"], bf["R"],
                    bf["Dsp"], bf["dest"], bf["imm_cnt"], bf["imm_off"], bf["imm_idx"], B_new, bf["rec"])
    return bf["rec"][0]


def immigration_plan(N, n, seed, G):
    """Places of all immigrants of a run (patch, slot), from a generator seeded seed + 4,000,037; immigrant q
    (1-based) arrives at generation q * IMM_EVERY. Independent of the arm."""
    q = G // IMM_EVERY
    rng = np.random.default_rng(seed + 4_000_037)
    return rng.integers(0, N, size=q), rng.integers(0, n, size=q)


def immigrate(B, q, patch, slot):
    """Replace one breeder by immigrant q: D0 (z = 0) if q is odd, Dhalf (half the replaced z) if even; b1, b2 kept."""
    z = B[patch, slot, 2]
    B[patch, slot, 2] = 0.0 if q % 2 == 1 else 0.5 * z
    B[patch, slot, 3] = float(q)


def segment_seed(seed, seg):
    """Numba generator seed of Part C segment seg (each segment reseeds, so a run can restart from any checkpoint)."""
    return seed * 1_000 + seg


def run_segment(state, n, c, shuffle, seed, seg, seg_len, G, m=0.01, k=100):
    """Advance a Part C run by one segment (generations seg*seg_len + 1 .. (seg+1)*seg_len).
    state: dict(B, last_seen (int64, length n_imm + 1; -1 = never present), g). Returns (new state, record) with
    record: z (mean breeder z per generation of the segment), refills (per generation), and every REC_EVERY
    generations: rec_g, deciles (9), n_low (breeders with z < LOW_Z), n_below_half (z below half the mean z), d0, dhalf
    (breeders descended from D0 / Dhalf immigrants)."""
    B = state["B"].copy()
    last_seen = state["last_seen"].copy()
    g = state["g"]
    if g != seg * seg_len:
        raise ValueError(f"state at generation {g}, segment {seg} starts at {seg * seg_len}")
    N = B.shape[0]
    patches, slots = immigration_plan(N, n, seed, G)
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, k, shuffle)
    zt = np.empty(seg_len)
    refills = np.zeros(seg_len, np.int32)
    recs = dict(rec_g=[], deciles=[], n_low=[], n_below_half=[], d0=[], dhalf=[])
    _seed(segment_seed(seed, seg))
    n_imm = len(last_seen) - 1
    for t in range(seg_len):
        refills[t] = int(gen_mut(B, B_new, n, k, m, c, shuffle, bf))
        B, B_new = B_new, B
        g += 1
        if g % IMM_EVERY == 0:
            q = g // IMM_EVERY
            immigrate(B, q, patches[q - 1], slots[q - 1])
        z = B[:, :, 2]
        zt[t] = z.mean()
        ids = B[:, :, 3].astype(np.int64).ravel()
        cnt = np.bincount(ids, minlength=n_imm + 1)
        last_seen[cnt > 0] = g
        if g % REC_EVERY == 0:
            zm = zt[t]
            recs["rec_g"].append(g)
            recs["deciles"].append(np.quantile(z, DECILES))
            recs["n_low"].append(int((z < LOW_Z).sum()))
            recs["n_below_half"].append(int((z < 0.5 * zm).sum()))
            recs["d0"].append(int(cnt[1::2].sum()))
            recs["dhalf"].append(int(cnt[2::2].sum()))
    rec = dict(z=zt, refills=refills, rec_g=np.array(recs["rec_g"], np.int64),
               deciles=np.array(recs["deciles"]).reshape(-1, 9), n_low=np.array(recs["n_low"], np.int32),
               n_below_half=np.array(recs["n_below_half"], np.int32), d0=np.array(recs["d0"], np.int32),
               dhalf=np.array(recs["dhalf"], np.int32))
    return dict(B=B, last_seen=last_seen, g=g), rec


def start_state(B_res, G):
    """Part C start: the burn-in state (z = 0, ids 0), no immigrant seen yet."""
    if (B_res[:, :, 2] != 0).any() or (B_res[:, :, 3] != 0).any():
        raise ValueError("resident state must have z = 0 and ids 0")
    last_seen = np.full(G // IMM_EVERY + 1, -1, np.int64)
    return dict(B=B_res.copy(), last_seen=last_seen, g=0)


# ---------------------------------------------------------------- Part C measures

def smoothed(z_with_g0, window=1_000):
    """w(g) = mean z over generations g - window + 1 .. g, for g = window .. G (z_with_g0[0] is generation 0).
    Returns (gs, w)."""
    x = np.asarray(z_with_g0[1:], float)
    cs = np.r_[0.0, np.cumsum(x)]
    w = (cs[window:] - cs[:-window]) / window
    gs = np.arange(window, len(x) + 1)
    return gs, w


def holds(z_with_g0, floor, g_from=5_000, window=1_000, terminal=100):
    """Registered (L1) measure: w(g) >= floor for every g from g_from to the end, and the mean z of the last `terminal`
    generations >= floor. Returns (holds, lowest w from g_from, terminal mean)."""
    gs, w = smoothed(z_with_g0, window)
    sel = gs >= g_from
    wmin = float(w[sel].min()) if sel.any() else float("nan")
    term = float(np.mean(z_with_g0[-terminal:]))
    return bool(sel.any() and wmin >= floor and term >= floor), wmin, term


def breached_by(z_with_g0, floor, g_until, g_from=5_000, window=1_000):
    """Hard-failure measure: w(g) < floor for some g in [g_from, g_until]."""
    gs, w = smoothed(np.asarray(z_with_g0)[:g_until + 1], window)
    sel = gs >= g_from
    return bool(sel.any() and (w[sel] < floor).any())


def dips(z_with_g0, floor, g_from=5_000, window=1_000, recover=5_000):
    """Recovery record: stretches of g >= g_from with w(g) < floor. Returns list of (start, length, recovered within
    `recover` generations of the start: w back at or above floor)."""
    gs, w = smoothed(z_with_g0, window)
    sel = gs >= g_from
    gs, w = gs[sel], w[sel]
    below = w < floor
    out = []
    i = 0
    while i < len(below):
        if below[i]:
            j = i
            while j < len(below) and below[j]:
                j += 1
            rec = j < len(below) and gs[j] - gs[i] <= recover
            out.append((int(gs[i]), int(j - i), bool(rec)))
            i = j
        else:
            i += 1
    return out


# ---------------------------------------------------------------- Part B

def run_common_closed(B_res, n, c, G, seed, z_h, frac=0.5, k=100):
    """Dilemma measure of `kg_lineage.run_common` (same placement: a share frac of all breeders, drawn uniformly by a
    generator seeded seed + 3,000,017, become helpers z = z_h, id 1; X arm; all mutation off) with the closed refill
    rule of every test run here (`kg_lasts.step_closed`). Returns (helper share per generation, refilled patches)."""
    B = B_res.copy()
    N, n_ = B.shape[0], B.shape[1]
    flat = np.random.default_rng(seed + 3_000_017).choice(N * n_, size=int(round(frac * N * n_)), replace=False)
    B.reshape(-1, NC)[flat, 2] = z_h
    B.reshape(-1, NC)[flat, 3] = 1
    B_new = np.empty_like(B)
    bf = L.buffers(N, n, k, True)
    share = np.full(G + 1, np.nan)
    share[0] = (B[:, :, 3] == 1).mean()
    refills = 0
    _seed(seed)
    for g in range(1, G + 1):
        refills += int(L.gen(B, B_new, n, k, c, True, bf))
        B, B_new = B_new, B
        share[g] = (B[:, :, 3] == 1).mean()
    return share, refills
