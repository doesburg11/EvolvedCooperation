"""Rung 17b screen (not registered, not a test; 2026-12-02): rung 17a2's registered model (random placement order,
heritable g and b) plus LIFETIME IMITATION. At the end of each transition (after placement, gene inheritance,
mutation and movement), each living individual i, with probability P, picks a uniformly random occupied Moore
neighbour j (none: nothing); if j's carried energy exceeds i's, i copies j's (g, b) with probability
min(1, (E_j - E_i) / SCALE), SCALE = kappa = 4 (birth cost). Copies use a pre-imitation snapshot (synchronous).
Offspring start from their parent's genes (17a2 rules); newborns carry energy 0, so they copy any neighbour with more.
Labels (founder lineages) are unchanged. P = 0 reproduces rung 17a2's run_sp exactly (checked by --check).

Usage: PYTHONPATH=. python -m ...rung17b_imitation.probe_imitation [--check]  (writes probe_output.txt)
"""
import inspect
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import run as R

HERE = Path(__file__).resolve().parent
SCALE = 4.0
PS = (0.0, 0.01, 0.05, 0.2)
SEEDS = (0, 1, 2, 3)
GENS = 2000


@njit(cache=False)
def imitate(G, Bg, E, pos, grid, W, H, p, scale, cnt):
    n = G.shape[0]
    G0, B0 = G.copy(), Bg.copy()
    nb = np.empty(8, np.int64)
    occ = np.empty(8, np.int64)
    for i in range(n):
        if np.random.random() >= p:
            continue
        cnt[0] += 1
        m = M.neighbours(pos[i], W, H, nb)
        k = 0
        for u in range(m):
            if grid[nb[u]] >= 0:
                occ[k] = grid[nb[u]]
                k += 1
        if k == 0:
            continue
        j = occ[np.random.randint(0, k)]
        d = E[j] - E[i]
        if d > 0.0 and np.random.random() < min(1.0, d / scale):
            cnt[1] += 1
            G[i] = G0[j]
            Bg[i] = B0[j]


_src = inspect.getsource(M.run_sp).replace("def run_sp(", "def run_sp_imit(imit_p, imcnt, ", 1)
_hook = "                    G, Bg = Gn, Bn\n"
assert _src.count(_hook) == 1
_src = _src.replace(_hook, _hook + "                    if imit_p > 0.0:\n"
                    "                        imitate(G, Bg, Ecar_new, pos, grid, W, H, imit_p, SCALE_, imcnt[g])\n")
_ns = dict(vars(M))
_ns.update(imitate=imitate, SCALE_=SCALE)
exec(compile(_src, "run_sp_imit", "exec"), _ns)
run_sp_imit = _ns["run_sp_imit"]


def kw(gens):
    return dict(gens=gens, n=R.N, k=R.K, b=R.B_, c=R.C_, s=R.S_, pe=R.P_EMP, r=R.R_REP, memory=R.MEMORY, lam=R.LAM,
                kappa=R.KAPPA, food=R.FOOD, starve=R.STARVE, theta=R.THETA, ro=R.RO, fcap=R.FCAP, share=R.SHARE,
                forage=R.FORAGE, pdeath=R.PDEATH, catch=R.CATCH, genes=True, sigma=R.SIGMA, rand_place=True)


RARE_STARTS = ((0.0, 0.05, 0.95), (0.0, 0.2, 0.8), (0.0, 0.35, 0.65))   # (ALLC, DISC, ALLD)
RARE_PS = (0.0, 0.05, 0.2)
if "--low" in sys.argv:   # last screen (hard stop agreed 2026-12-02: closes 17b unless P 0.2 beats P 0 at some start)
    RARE_STARTS = ((0.0, 0.005, 0.995), (0.0, 0.01, 0.99), (0.0, 0.02, 0.98))
    RARE_PS = (0.0, 0.2)


def one(job):
    p, arm, seed = job[:3]
    start = job[3] if len(job) > 3 else R.MAIN
    t0 = time.time()
    imcnt = np.zeros((GENS, 2), np.int64)
    out = run_sp_imit(p, imcnt, R.Q, R.O, R.E, R.A, 0.001, start, R.ARMS[arm], seed, R.GRID, **kw(GENS))
    counts, ext, gs = out[0], out[10], out[17]
    return dict(start=start, p=p, arm=arm, seed=seed, ext=int(ext), gs=gs, n=counts[:, 2], imcnt=imcnt, sec=time.time() - t0)


def check():
    a = M.run(R.Q, R.O, R.E, R.A, 0.001, R.MAIN, 0, 5600, space=True, grid=R.GRID, free_space=True, **{
        k: v for k, v in kw(60).items()})
    b = run_sp_imit(0.0, np.zeros((60, 2), np.int64), R.Q, R.O, R.E, R.A, 0.001, R.MAIN, 0, 5600, R.GRID, **kw(60))
    for x, y in zip(a, b):
        assert np.array_equal(np.asarray(x), np.asarray(y), equal_nan=True)
    print("P = 0 equals rung 17a2 run (60 steps, seed 5600)")


def main():
    jobs = [(p, arm, s) for p in PS for arm in ("test", "shuffled") for s in SEEDS]
    with Pool(len(jobs)) as pool:
        res = pool.map(one, jobs)
    lines = [__doc__.split("\n\n")[0], f"{GENS} steps, seeds {SEEDS}; columns: P arm seed | ext | mean g, mean b, "
             "uncond share, disc share, defector share at step 1000 | same, mean over steps 1501-2000 | "
             "imitation attempts / copies per individual-step (late) | min n"]
    for r in res:
        gs, L = r["gs"], slice(1501, GENS + 1)
        late = np.nanmean(gs[L], axis=0) if np.isfinite(gs[L, 0]).any() else np.full(6, np.nan)
        nl = r["n"][1501:GENS + 1].sum()
        ia, ic = r["imcnt"][1500:].sum(axis=0) / max(nl, 1)
        f = lambda v: " ".join(f"{x:.3f}" for x in (v[0], v[1], v[3], v[2], v[4]))
        lines.append(f"{r['p']:<5} {r['arm']:<8} {r['seed']} | {r['ext']:>5} | {f(gs[1000])} | {f(late)} | "
                     f"{ia:.4f} {ic:.4f} | {r['n'][1:].min()}  ({r['sec']:.0f}s)")
    txt = "\n".join(lines) + "\n"
    (HERE / "probe_output.txt").write_text(txt)
    print(txt)


def rare():
    jobs = [(p, arm, s, st) for st in RARE_STARTS for p in RARE_PS for arm in ("test", "shuffled") for s in SEEDS]
    with Pool(32) as pool:
        res = pool.map(one, jobs)
    lines = ["Spread-from-rare screen (2026-12-02): as above, but started with DISC share d and ALLD 1 - d (no ALLC), "
             f"random placement; {GENS} steps, seeds {SEEDS}. Columns: d P arm seed | ext | mean g, mean b, uncond, "
             "disc, defector share at step 1000 | same, mean over steps 1501-2000 | attempts / copies per "
             "individual-step (late) | min n"]
    for r in res:
        gs, L = r["gs"], slice(1501, GENS + 1)
        late = np.nanmean(gs[L], axis=0) if np.isfinite(gs[L, 0]).any() else np.full(6, np.nan)
        nl = r["n"][1501:GENS + 1].sum()
        ia, ic = r["imcnt"][1500:].sum(axis=0) / max(nl, 1)
        f = lambda v: " ".join(f"{x:.3f}" for x in (v[0], v[1], v[3], v[2], v[4]))
        lines.append(f"{r['start'][1]:<4} {r['p']:<4} {r['arm']:<8} {r['seed']} | {r['ext']:>5} | {f(gs[1000])} | "
                     f"{f(late)} | {ia:.4f} {ic:.4f} | {r['n'][1:].min()}")
    txt = "\n".join(lines) + "\n"
    (HERE / ("probe_low_output.txt" if "--low" in sys.argv else "probe_rare_output.txt")).write_text(txt)
    print(txt)


if __name__ == "__main__":
    check() if "--check" in sys.argv else rare() if "--rare" in sys.argv else main()
