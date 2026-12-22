"""Indirect-reciprocity lasts test (../../../../level2_lasts_ir/README.md): resident burn-ins, trial states with one
invader founder and one neutral marker founder, and trials run until one of the two lineages fixes, both are lost,
the population dies out, or G_MAX states (censored).

Model: rung 17a2's setting (rung17b_imitation's runner constants, imitation off) on a smaller grid (GRID), through
model.run_sp of this folder. Labels are lineages only (behaviour comes from the genes g, b): in a trial the invader
founder is the ALLD label block (index 0), the marker founder the ALLC label block (index 1), residents the DISC
block. Mutation is off in trials (mu = 0; labels never mutate), so loss and fixation of a lineage are absorbing.
"""

from __future__ import annotations

import time

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17b_imitation import run as R17

GRID = (20, 16)
N = GRID[0] * GRID[1]                     # capacity (cells)
FOOD = N                                  # rung 17a2's food per cell (2,000 units on 2,000 cells); a multiple of 8
START = (0.1, 0.8, 0.1)                   # rung 17a2's start (ALLC, DISC, ALLD) for burn-ins
MU_BURN = 0.001                           # rung 17a2's mutation rate (burn-ins only)
BURN_GENS = 4000                          # rung 17a2's horizon
CHUNK = 250                               # states per model call in a trial
G_MAX = 100_000                           # trial horizon in states (censored beyond)
T_GROWTH = (50, 100, 200, 400)            # states at which lineage sizes are kept (primary set in the README)
INVADERS = ("D0", "Dhalf", "ALLC", "M")   # "M" as invader: the Stage 0 calibration (two markers)
ARMS = {"T": 0, "X": 1}                   # T: reputations intact; X: rung 17a2's shuffled arm

assert FOOD % R17.CATCH == 0


def _kw(gens, **extra):
    kw = dict(gens=gens, n=N, k=R17.K, b=R17.B_, c=R17.C_, s=R17.S_, pe=R17.P_EMP, r=R17.R_REP, memory=R17.MEMORY,
              lam=R17.LAM, kappa=R17.KAPPA, food=FOOD, starve=R17.STARVE, theta=R17.THETA, ro=R17.RO,
              fcap=R17.FCAP, share=R17.SHARE, forage=R17.FORAGE, pdeath=R17.PDEATH, catch=R17.CATCH, genes=True,
              sigma=R17.SIGMA, rand_place=R17.RAND_PLACE, imit_p=0.0)
    kw.update(extra)
    return kw


def state_of(out):
    """Saved state (na, nc, VT, Ecar, pos, grid, stock, G, Bg) from a run_sp result with return_state."""
    c = np.asarray(out[0])
    VT, Ecar, pos, grid, stock = out[17:22]
    return (int(c[-1, 0]), int(c[-1, 1]), np.asarray(VT), np.asarray(Ecar), np.asarray(pos), np.asarray(grid),
            np.asarray(stock), np.asarray(out[24]), np.asarray(out[25]))


def burnin(seed, gens=BURN_GENS, arm=0):
    """Rung 17a2's run (start 10/80/10, mutation on) on GRID. Returns (state, genestate, counts, ghist)."""
    out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, MU_BURN, START, arm, seed, GRID, return_state=True, **_kw(gens))
    if out[10] >= 0:
        raise RuntimeError(f"burn-in {seed} died out at state {out[10]}")
    return state_of(out), np.asarray(out[22]), np.asarray(out[0]), np.asarray(out[23])


def invader_genes(kind, g, b):
    """Genes (g, b) of an invader founder replacing a resident with genes (g, b)."""
    if kind == "D0":
        return 0.0, 0.0                    # unconditional defector
    if kind == "Dhalf":
        return 0.5 * g, 0.5 * b            # partial cheater: half the replaced resident's help chances
    if kind == "ALLC":
        return 1.0, 1.0                    # unconditional cooperator (helps those seen as bad too)
    if kind == "M":
        return g, b                        # neutral marker (Stage 0)
    raise ValueError(kind)


def trial_state(state, kind, rng):
    """Place one invader founder and one marker founder in a resident state.

    Two distinct residents are drawn uniformly (rng): the first becomes the invader founder (label block ALLD,
    index 0), the second the marker founder (label block ALLC, index 1); everything else of the two (cell, energy,
    views held and views of them) is kept. The invader's genes are set by invader_genes; the marker keeps its genes.
    Every individual of the saved state must be a resident (labels are re-assigned here)."""
    _, _, VT, Ecar, pos, grid, stock, G, Bg = state
    n = len(G)
    i, m = rng.choice(n, size=2, replace=False)
    order = np.concatenate(([i, m], np.delete(np.arange(n), [i, m])))
    VT2 = np.ascontiguousarray(VT[np.ix_(order, order)])
    pos2 = pos[order].copy()
    grid2 = -np.ones_like(grid)
    grid2[pos2] = np.arange(n)
    G2, B2 = G[order].copy(), Bg[order].copy()
    G2[0], B2[0] = invader_genes(kind, G2[0], B2[0])
    return (1, 1, VT2, Ecar[order].copy(), pos2, grid2, stock.copy(), G2, B2), (int(i), int(m))


def run_trial(init, arm, seed, g_max=G_MAX, chunk=CHUNK):
    """Run a trial from init (mutation off) until resolution or g_max states.

    Returns a dict: outcome in {"inv_fix", "mark_fix", "both_lost", "extinct", "censored"}, t_end (state at which it
    was resolved, or g_max), sizes {t: (invader, marker, n)} at T_GROWTH (after resolution the absorbing values),
    mean_g every 1,000 states (all individuals), cpu_s."""
    t0 = time.process_time()
    state = init
    sizes, mean_g = {}, []
    t = 0
    outcome, t_end = "censored", g_max
    while t < g_max:
        gens = min(chunk, g_max - t)
        out = M.run_sp(R17.Q, R17.O, R17.E, R17.A, 0.0, None, ARMS[arm] if isinstance(arm, str) else arm, seed,
                       GRID, return_state=True, init=state, reseed=(t == 0), **_kw(gens))
        c = np.asarray(out[0])
        gs = np.asarray(out[22])
        a, mk, n = c[1:, 0], c[1:, 1], c[1:, 2]
        res = np.nonzero((n == 0) | ((a == 0) & (mk == 0)) | (a == n) | (mk == n))[0]
        stop = t + gens if not len(res) else t + int(res[0]) + 1        # last state used from this chunk
        for tt in T_GROWTH:
            if t <= tt <= stop and tt not in sizes:
                sizes[tt] = tuple(int(v) for v in c[tt - t])
        for tt in range(((t + 999) // 1000) * 1000, stop + 1, 1000):
            if tt > 0 and (not mean_g or mean_g[-1][0] != tt):
                mean_g.append((tt, float(gs[tt - t, 0])))
        if len(res):
            a_, m_, n_ = (int(v) for v in c[stop - t])
            t_end = stop
            if n_ == 0:
                outcome = "extinct"
            elif a_ == n_:
                outcome = "inv_fix"
            elif m_ == n_:
                outcome = "mark_fix"
            else:
                outcome = "both_lost"
            for tt in T_GROWTH:                # registered: counts at resolution are kept for later checkpoints
                if tt > t_end:
                    sizes[tt] = (a_, m_, n_)
            break
        state = state_of(out)
        t += gens
    return dict(outcome=outcome, t_end=int(t_end), sizes={str(k): v for k, v in sorted(sizes.items())},
                mean_g=mean_g, cpu_s=time.process_time() - t0)
