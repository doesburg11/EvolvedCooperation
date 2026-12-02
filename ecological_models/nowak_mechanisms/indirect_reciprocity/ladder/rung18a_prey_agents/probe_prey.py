"""Rung 18a screen (not registered, not a test; 2026-12-02): rung 17a2's registered model (heritable g and b,
random placement order, foraging movement, catches of 8) with the catches that fell on random cells replaced by
PREY AGENTS living on the same 50 x 40 grid (at most one prey per cell; a prey is a stock of 8 on its cell).
Each step, before predators eat: (1) each prey dies with probability DELTA; (2) each surviving prey (snapshot, ascending
cell) reproduces with probability BETA into one uniformly random Moore neighbour cell if that cell holds no prey
(grass is implicit: one prey per cell is the local carrying capacity); (3) each prey (snapshot, ascending cell) moves
to one uniformly random Moore neighbour cell if it holds no prey. Then, as in rung 16a, each predator eats the stock on
its cell with probability P_CATCH (8 units = one prey, which dies; otherwise the prey escapes and stays; agreed
2026-12-02 after a first test with certain catches: all prey eaten by step 10, predators extinct at step 26). Predators' foraging step (move to the neighbouring empty cell with the
most stock) now moves towards prey. Start: prey on each cell with probability 0.5 (draws after the placement
permutation). BETA and DELTA are passed through the unused food argument F = 8 * (10000 * round(100 P_CATCH) + 100 * round(100 BETA) + round(100 DELTA)).

Question: does the predator-prey system coexist for GENS steps, and is the predator food supply comparable with
rung 16a's (250 catches = 2,000 units per step)? Kill rule (agreed 2026-12-02): if no setting coexists, 18a stops.

Usage: PYTHONPATH=. python -m ...rung18a_prey_agents.probe_prey   (writes probe_output.txt)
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
SETTINGS = [(pc, b, 0.02) for pc in (0.1, 0.3) for b in (0.3, 0.9)]   # (P_CATCH, BETA, DELTA), agreed 2026-12-02
SEEDS = (0, 1)
GENS = 2000
P0 = 0.5


@njit(cache=False)
def prey_catch(stock, S, F, pos, food, B, H, D):
    code = F // S
    pc = (code // 10000) / 100.0
    beta = ((code // 100) % 100) / 100.0
    delta = (code % 100) / 100.0
    cap = stock.shape[0]
    W, Hh = 50, 40
    nb = np.empty(8, np.int64)
    for c2 in range(cap):
        B[c2] = stock[c2]
        H[c2] = 0
        if stock[c2] > 0 and np.random.random() < delta:
            stock[c2] = 0
    snap = np.empty(cap, np.int64)
    m = 0
    for c2 in range(cap):
        if stock[c2] > 0:
            snap[m] = c2
            m += 1
    for u in range(m):                      # births
        if np.random.random() < beta:
            M.neighbours(snap[u], W, Hh, nb)
            t = nb[np.random.randint(0, 8)]
            if stock[t] == 0:
                stock[t] = S
                H[t] = 1
    m = 0
    for c2 in range(cap):
        if stock[c2] > 0:
            snap[m] = c2
            m += 1
    for u in range(m):                      # movement
        M.neighbours(snap[u], W, Hh, nb)
        t = nb[np.random.randint(0, 8)]
        if stock[t] == 0:
            stock[t] = S
            stock[snap[u]] = 0
    for c2 in range(cap):
        D[c2] = stock[c2]
    for i in range(pos.shape[0]):
        food[i] = 0
        if stock[pos[i]] > 0 and np.random.random() < pc:   # catch succeeds; otherwise the prey escapes
            food[i] = stock[pos[i]]
            stock[pos[i]] = 0
    return 0


@njit(cache=False)
def no_check(*args):
    return 0


@njit(cache=False)
def init_prey(cap, S):
    st = np.zeros(cap, np.int64)
    for c2 in range(cap):
        if np.random.random() < P0:
            st[c2] = S
    return st


assert R.GRID == (50, 40)
_ns = dict(vars(M))
_ns.update(located_catch=prey_catch, check_catch=no_check, init_prey=init_prey)
_g = inspect.getsource(M.generation_sp.py_func).replace("cache=True", "cache=False")
assert _g.lstrip().startswith("@njit"); exec(compile(_g, "generation_sp_prey", "exec"), _ns)
GLOBAL = "--global" in sys.argv   # diagnostic (agreed 2026-12-02, hard stop): offspring placed on a uniformly random empty cell
if GLOBAL:
    SETTINGS = [(0.1, 0.9, 0.02), (0.3, 0.9, 0.02)]   # the two coexisting settings
    _sp = inspect.getsource(M.spatial_step.py_func).replace("cache=True", "cache=False")
    for a, b in (("        for rad in (1, 2):\n", "        for rad in (1, 2):\n            if GLOBAL_:\n                break\n"),
                 ("        if tier[t] >= 2:", "        if tier[t] >= 2 and not GLOBAL_:")):
        assert _sp.count(a) == 1
        _sp = _sp.replace(a, b)
    _ns["GLOBAL_"] = True
    exec(compile(_sp, "spatial_step_global", "exec"), _ns)
_r = inspect.getsource(M.run_sp).replace("def run_sp(", "def run_sp_prey(", 1)
_old = "    stock = np.zeros(cap, np.int64)\n"
assert _r.count(_old) == 1
_r = _r.replace(_old, "    stock = init_prey(cap, int(catch))\n")
exec(compile(_r, "run_sp_prey", "exec"), _ns)
run_sp_prey = _ns["run_sp_prey"]


def one(job):
    pc, beta, delta, arm, seed = job
    t0 = time.time()
    F = R.CATCH * (10000 * round(100 * pc) + 100 * round(100 * beta) + round(100 * delta))
    out = run_sp_prey(R.Q, R.O, R.E, R.A, 0.001, R.MAIN, R.ARMS[arm], seed, R.GRID, gens=GENS, n=R.N, k=R.K,
                      b=R.B_, c=R.C_, s=R.S_, pe=R.P_EMP, r=R.R_REP, memory=R.MEMORY, lam=R.LAM, kappa=R.KAPPA,
                      food=F, starve=R.STARVE, theta=R.THETA, ro=R.RO, fcap=R.FCAP, share=R.SHARE, forage=R.FORAGE,
                      pdeath=R.PDEATH, catch=R.CATCH, genes=True, sigma=R.SIGMA, rand_place=True)
    counts, ext, fohist, gs = out[0], out[10], out[14], out[17]
    return dict(pc=pc, beta=beta, delta=delta, arm=arm, seed=seed, ext=int(ext), n=counts[:, 2], eaten=fohist[:, 1],
                gs=gs, sec=time.time() - t0)


def main():
    jobs = [(pc, b, d, arm, s) for pc, b, d in SETTINGS for arm in ("test", "shuffled") for s in SEEDS]
    with Pool(len(jobs)) as pool:
        res = pool.map(one, jobs)
    L = slice(1501, GENS + 1)
    lines = [__doc__.split("\n\n")[0], "", "GLOBAL BIRTH PLACEMENT: every offspring on a uniformly random empty cell (diagnostic)." if GLOBAL else "", f"{GENS} steps, seeds {SEEDS}, start {R.MAIN} (17a2 main). Columns: p_catch beta delta arm "
             "seed | extinct at | predators: mean (min) over steps 1501-2000 | prey eaten per step, late mean (16a: 250) "
             "| mean g at 1000, late mean g | late disc / uncond / defector share"]
    for r in res:
        gs = r["gs"]
        late = np.nanmean(gs[L], axis=0) if np.isfinite(gs[L, 0]).any() else np.full(6, np.nan)
        nl = r["n"][L]
        lines.append(f"{r['pc']:<4} {r['beta']:<4} {r['delta']:<4} {r['arm']:<8} {r['seed']} | {r['ext']:>5} | {nl.mean():7.1f} "
                     f"({nl.min():4d}) | {r['eaten'][1500:].mean() / R.CATCH:6.1f} | {gs[1000, 0]:.3f} {late[0]:.3f} | "
                     f"{late[3]:.3f} {late[2]:.3f} {late[4]:.3f}  ({r['sec']:.0f}s)")
    txt = "\n".join(lines) + "\n"
    (HERE / ("probe_global_output.txt" if GLOBAL else "probe_output.txt")).write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
