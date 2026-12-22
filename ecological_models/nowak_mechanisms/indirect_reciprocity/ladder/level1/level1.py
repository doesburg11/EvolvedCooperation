"""Indirect-reciprocity level-1 test at 320 cells (../../../../level1_ir/README.md): trials and runs.

Model: the lasts test's model (../level2_lasts/model.py, imported, not edited) with the lasts test's settings
(../level2_lasts/lasts.py: GRID, FOOD and rung 17a2's runner constants). Labels are lineages only (behaviour comes
from the genes g, b); individuals are stored in label blocks [ALLD][ALLC][DISC].

Part A (arises): a fresh start with F discriminator founders (DISC block, genes (1, 0)), F neutral marker founders
(ALLC block, genes (0, 0)) and N - 2F defectors (ALLD block, genes (0, 0)), cells uniformly random; mutation off;
run until the discriminator group or the marker group holds the whole population (fixed), both are lost, the
population dies out, or G_MAX states (censored). Calibration (Stage 0): the DISC block also starts as defectors.

Part B (dilemma, shuffled arm only): mixed start (half DISC, half ALLD) and pure starts (all DISC, all ALLD).

Part C (the run with invaders arising): a fresh start with F discriminators (DISC block) among N - F defectors (ALLD
block), mutation on (rung 17a2's rate and step); every IMM_EVERY states one individual drawn uniformly is replaced by
an exact D0 or Dhalf immigrant (alternating, D0 first). At the first immigration every individual is relabelled DISC
(labels are bookkeeping); from then on D0-immigrant lineages are the ALLD block and Dhalf-immigrant lineages the ALLC
block, so their descendants can be counted.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import lasts as L

M, R17 = L.M, L.R17
GRID, N = L.GRID, L.N
F = 6                                     # founders per tagged group: 2% of 320 cells, rounded down (6.4)
START_A = (F / N, F / N, (N - 2 * F) / N)  # (ALLC, DISC, ALLD) shares of the fresh start
START_C = (0.0, F / N, (N - F) / N)
CHUNK = 250                               # states per model call in a Part A trial
G_MAX = 100_000                           # Part A trial horizon (the lasts test's)
T_GROWTH = (50, 100, 200, 400, 1000)      # states at which group sizes are kept (primary 200, as in the lasts test)
ARMS = {"T": 0, "X": 1}
MU = L.MU_BURN                            # rung 17a2's mutation rate (Part C)
IMM_EVERY = 200                           # states between immigrants (Part C)
C_STATES = 100_000                        # Part C length (states)
B_MIX_STATES = 200                        # Part B, mixed runs
B_PURE_STATES = 1000                      # Part B, pure runs (mean population over states 501-1000)

assert round(START_A[2] * N) == N - 2 * F and round(START_A[0] * N) == F
assert round(START_C[2] * N) == N - F and round(START_C[0] * N) == 0


def _arm(arm):
    return ARMS[arm] if isinstance(arm, str) else int(arm)


# ------------------------------------------------------------------ Part A

def run_arises(arm, seed, calib=False, g_max=G_MAX, chunk=CHUNK):
    """One Part A trial (mutation off). Returns a dict: outcome in {"inv_fix" (the discriminator group holds the whole
    population), "mark_fix", "both_lost", "extinct", "censored"}, t_end, sizes {t: (disc group, marker group, n)} at
    T_GROWTH (after resolution the counts at resolution), mean_g every 1,000 states, n_end, cpu_s."""
    t0 = time.process_time()
    sizes, mean_g = {}, []
    t = 0
    outcome, t_end, n_end = "censored", g_max, None
    state = None
    while t < g_max:
        gens = min(chunk, g_max - t)
        if state is None:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, START_A, _arm(arm), seed, GRID, return_state=True,
                           markers=True, disc_defect=bool(calib), **L._kw(gens))
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, None, _arm(arm), seed, GRID, return_state=True,
                           init=state, reseed=False, **L._kw(gens))
        c = np.asarray(out[0])
        gs = np.asarray(out[22])
        a, mk, n = c[:, 0], c[:, 1], c[:, 2]
        d = n - a - mk
        if t == 0 and not (a[0] == N - 2 * F and mk[0] == F and d[0] == F):
            raise RuntimeError("Part A start does not match the registration")
        a, mk, n, d = a[1:], mk[1:], n[1:], d[1:]
        res = np.nonzero((n == 0) | ((d == 0) & (mk == 0)) | (d == n) | (mk == n))[0]
        stop = t + gens if not len(res) else t + int(res[0]) + 1
        for tt in T_GROWTH:
            if t < tt <= stop and str(tt) not in sizes:
                j = tt - t - 1
                sizes[str(tt)] = (int(d[j]), int(mk[j]), int(n[j]))
        for tt in range(((t + 1000) // 1000) * 1000, stop + 1, 1000):
            mean_g.append((tt, float(gs[tt - t, 0])))
        if len(res):
            j = int(res[0])
            d_, m_, n_ = int(d[j]), int(mk[j]), int(n[j])
            t_end, n_end = stop, n_
            if n_ == 0:
                outcome = "extinct"
            elif d_ == n_:
                outcome = "inv_fix"
            elif m_ == n_:
                outcome = "mark_fix"
            else:
                outcome = "both_lost"
            for tt in T_GROWTH:
                if tt > t_end:
                    sizes[str(tt)] = (d_, m_, n_)
            break
        n_end = int(n[-1])
        state = L.state_of(out)
        t += gens
    return dict(outcome=outcome, t_end=int(t_end), sizes=dict(sorted(sizes.items(), key=lambda kv: int(kv[0]))),
                mean_g=mean_g, n_end=n_end, cpu_s=time.process_time() - t0)


# ------------------------------------------------------------------ Part B

def run_mixed(seed, states=B_MIX_STATES):
    """Shuffled arm, half DISC (1, 0) and half ALLD (0, 0), mutation off. Returns the DISC share of the population at
    the end (1.0 if the population died out, counted against the dilemma) and the population."""
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, (0.0, 0.5, 0.5), 1, seed, GRID, **L._kw(states))
    c = np.asarray(out[0])
    a, mk, n = (int(v) for v in c[-1])
    if out[10] >= 0 or n == 0:
        return dict(share=1.0, n=0, extinct=True)
    return dict(share=(n - a - mk) / n, n=n, extinct=False)


def run_pure(kind, seed, states=B_PURE_STATES):
    """Shuffled arm, all DISC ("C") or all ALLD ("D"), mutation off. Mean population over states 501-1000 (0 after
    an extinction)."""
    start = (0.0, 1.0, 0.0) if kind == "C" else (0.0, 0.0, 1.0)
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, start, 1, seed, GRID, **L._kw(states))
    n = np.asarray(out[0])[:, 2].astype(float)
    return dict(mean_n=float(n[501:].mean()), extinct=bool(out[10] >= 0))


# ------------------------------------------------------------------ Part C

def immigrate(state, kind, rng):
    """Replace one individual, drawn uniformly (rng), by an exact immigrant: D0 (0, 0) joins the ALLD block, Dhalf
    (half the replaced individual's g and b) the ALLC block. The immigrant keeps the replaced individual's cell,
    energy and views (held and of it). Returns (new state, replaced index)."""
    na, nc, VT, Ecar, pos, grid, stock, G, Bg = state
    n = len(G)
    r = int(rng.integers(0, n))
    blk_a = [i for i in range(na) if i != r]
    blk_c = [i for i in range(na, na + nc) if i != r]
    blk_d = [i for i in range(na + nc, n) if i != r]
    if kind == "D0":
        blk_a.append(r)
    elif kind == "Dhalf":
        blk_c.append(r)
    else:
        raise ValueError(kind)
    order = np.array(blk_a + blk_c + blk_d, np.int64)
    VT2 = np.ascontiguousarray(VT[np.ix_(order, order)])
    pos2 = pos[order].copy()
    grid2 = -np.ones_like(grid)
    grid2[pos2] = np.arange(n)
    G2, B2 = G[order].copy(), Bg[order].copy()
    k = len(blk_a) - 1 if kind == "D0" else len(blk_a) + len(blk_c) - 1
    G2[k], B2[k] = L.invader_genes(kind, G[r], Bg[r])
    return (len(blk_a), len(blk_c), VT2, Ecar[order].copy(), pos2, grid2, stock.copy(), G2, B2), r


def run_level1(arm, seed, states=C_STATES, every=IMM_EVERY):
    """One Part C run. Returns per-state mean g (float32, NaN after an extinction), every 100 states the gene-state
    row and the sizes of the D0 and Dhalf immigrant lineages, the immigrant log and the extinction state."""
    t0 = time.process_time()
    rng = np.random.default_rng(seed + 3_000_017)
    mean_g = np.full(states, np.nan, np.float32)
    rows = []                                   # (state, mean g, mean b, disc, uncond, defect, other, d0, dhalf, n)
    imm = []
    state = None
    t = 0
    extinct_at = -1
    k = 0
    while t < states:
        gens = min(every, states - t)
        if state is None:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, START_C, _arm(arm), seed, GRID, return_state=True,
                           **L._kw(gens))
            c0 = np.asarray(out[0])[0]
            if not (c0[0] == N - F and c0[1] == 0 and c0[2] == N):
                raise RuntimeError("Part C start does not match the registration")
        else:
            out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU, None, _arm(arm), seed, GRID, return_state=True,
                           init=state, reseed=False, **L._kw(gens))
        c = np.asarray(out[0])
        gs = np.asarray(out[22])
        mean_g[t:t + gens] = gs[1:, 0]
        for j in range(gens):
            tt = t + j + 1
            if tt % 100 == 0:
                a_, mk_, n_ = (int(v) for v in c[j + 1])
                d0, dh = (a_, mk_) if k > 0 else (0, 0)     # before the first immigrant the ALLD block is residents
                rows.append([tt] + [float(v) for v in gs[j + 1]] + [d0, dh, n_])
        if out[10] >= 0:
            extinct_at = t + int(out[10])
            break
        t += gens
        if t >= states:
            break
        st = L.state_of(out)
        if k == 0:
            st = (0, 0) + st[2:]                # first immigration: everyone relabelled DISC (bookkeeping)
        kind = "D0" if k % 2 == 0 else "Dhalf"
        st, r = immigrate(st, kind, rng)
        imm.append((t, kind, float(st[7][st[0] - 1] if kind == "D0" else st[7][st[0] + st[1] - 1])))
        k += 1
        state = st
    return dict(mean_g=mean_g, rows=np.array(rows, np.float64), imm=imm, extinct_at=int(extinct_at),
                cpu_s=time.process_time() - t0)


def window_means(mean_g, w=1000):
    """w(s) for s = w .. len: the mean of mean g over states s - w + 1 .. s (index s - w)."""
    x = np.asarray(mean_g, np.float64)
    cs = np.concatenate(([0.0], np.cumsum(x)))
    return (cs[w:] - cs[:-w]) / w
