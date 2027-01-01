"""Runs the whole screen and writes data/results.json and data/verdict.json. No options: see config.py."""
import json
import os
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.stats import mannwhitneyu

from ecological_models.social_learning_screen.config import (
    A, A_SEEDS, A_TOL_FITNESS, A_TOL_SHARE, A_U, ALL, ALPHA, BURN, CELLS, GAIN, GENE_MU, HOLD_RUNS, HOLD_SHARE,
    INTRO_AFTER, INTRO_BEFORE, INTRO_N, INTRO_RUNS, IS, MAP_BAR, MU, PRIMARY, RISE_FACTOR, SEED0, SEEDS, SIGMA, STEPS,
    WORKERS, WORLD)
from ecological_models.social_learning_screen.model import C, G, I, S, TYPE_GENES, rogers, rogers_equilibrium, run

OUT = Path(__file__).parent / "data"
COLS = ["n", "I", "G", "S", "C", "knowing", "p", "r", "labelled", "births", "payments", "copies", "n_min"]
# arm: (shuffled, founders, mutation rate, allowed types, sigma)
ARMS = {
    "alone_I": (False, I, 0.0, ALL, 0.0), "alone_G": (False, G, 0.0, ALL, 0.0),
    "alone_S": (False, S, 0.0, ALL, 0.0), "alone_C": (False, C, 0.0, ALL, 0.0),
    "I_and_S": (False, I, MU, IS, 0.0),
    "all_from_G": (False, G, MU, ALL, 0.0), "all_from_S": (False, S, MU, ALL, 0.0),
    "all_from_G_shuffled": (True, G, MU, ALL, 0.0), "all_from_S_shuffled": (True, S, MU, ALL, 0.0),
    "genes_from_G": (False, G, GENE_MU, ALL, SIGMA), "genes_from_G_shuffled": (True, G, GENE_MU, ALL, SIGMA)}
# introduction into guessers: (shuffled, type given to the labelled individuals)
INTROS = {"marker": (False, -1), "C": (False, C), "C_shuffled": (True, C)}


def world_job(job):
    seed, (T, c, a), arm = job
    w = WORLD
    if arm in ARMS:
        sh, start, mu, allowed, sigma = ARMS[arm]
        steps, burn, at, kind = STEPS, BURN, -1, -1
    else:
        sh, kind = INTROS[arm]
        start, mu, allowed, sigma = G, 0.0, ALL, 0.0
        steps, burn, at = INTRO_BEFORE + INTRO_AFTER, INTRO_BEFORE, INTRO_BEFORE
    out, full = run(seed, steps, burn, T, c, a, sh, start, mu, allowed, sigma, w["flow"], w["upkeep"], w["d"],
                    w["e_birth"], w["e_child"], w["k_foods"], w["n0"], TYPE_GENES, at, INTRO_N, kind, w["max_n"])
    return [float(x) for x in out] + [bool(full)]


def rogers_job(job):
    seed, u = job
    return rogers(seed, A["n"], A["gens"], A["burn"], u, A["b"], A["c"], A["s"], A["mu"], A["start"])


def above(x, y):
    return float(mannwhitneyu(x, y, alternative="greater").pvalue)


def judge_cell(r):
    """r: arm -> array (runs x columns). The three registered tests in one setting."""
    col = {k: i for i, k in enumerate(COLS)}
    lab = {k: r[k][:, col["labelled"]] for k in INTROS}
    p1 = max(above(lab["C"], lab["marker"]), above(lab["C"], lab["C_shuffled"]))
    rise = lab["C"].mean() / max(lab["marker"].mean(), lab["C_shuffled"].mean())
    pop = {k: r[k][:, col["n"]] for k in ARMS}
    best = max(("alone_I", "alone_G"), key=lambda k: pop[k].mean())
    starts = ("all_from_G", "all_from_S")
    p2 = max(above(pop[m], pop[k]) for m in starts for k in ("alone_I", "alone_G"))
    gain = min(pop[m].mean() for m in starts) / pop[best].mean() - 1
    sh = {k: r[k][:, col["C"]] for k in ARMS}
    held = [int((sh[k] >= HOLD_SHARE).sum()) for k in ("all_from_G", "all_from_S")]
    p3 = max(above(sh[k], sh[k + "_shuffled"]) for k in ("all_from_G", "all_from_S"))
    res = dict(rise=rise, p_rise=p1, best_without_copying=best, gain=gain, p_gain=p2, held=held, p_held=p3,
               gain_over_shuffled=[pop[m].mean() / pop[m + "_shuffled"].mean() - 1 for m in starts],
               labelled={k: v.mean() for k, v in lab.items()}, population={k: v.mean() for k, v in pop.items()},
               mix={k: r[k][:, 1:5].mean(0).tolist() for k in ARMS},
               p_gene={k: r[k][:, col["p"]].mean() for k in ("genes_from_G", "genes_from_G_shuffled")},
               r_gene={k: r[k][:, col["r"]].mean() for k in ("genes_from_G", "genes_from_G_shuffled")},
               paradox_I_and_S_vs_I=pop["I_and_S"].mean() / pop["alone_I"].mean() - 1)
    res["rises"] = bool(p1 < ALPHA and rise >= RISE_FACTOR)
    res["population_gains"] = bool(p2 < ALPHA and gain >= GAIN)
    res["holds"] = bool(min(held) >= HOLD_RUNS and p3 < ALPHA)
    res["passed"] = res["rises"] and res["population_gains"] and res["holds"]
    return res


def part_a_ok(part_a):
    return all(abs(x["share"] - x["theory"]) <= A_TOL_SHARE and abs(x["fitness_gap_over_b"]) <= A_TOL_FITNESS
               for x in part_a)


def decide(gate, full, extinct, primary_passed, settings_passed):
    if not gate or full or extinct:
        return "INVALID"
    if not primary_passed:
        return "NOT PASSED"
    return "PASSED, BROAD" if settings_passed >= MAP_BAR else "PASSED, NARROW"


def main():
    t = time.time()
    OUT.mkdir(exist_ok=True)
    with open(OUT / "attempt.txt", "x") as f:  # fails if an attempt was started before
        f.write(time.strftime("started %Y-%m-%d %H:%M:%S\n"))
    jobs, keys, seed = [], [], SEED0
    for cell in CELLS:
        for arm in list(ARMS) + list(INTROS):
            for _ in range(SEEDS if arm in ARMS else INTRO_RUNS):
                jobs.append((seed, cell, arm))
                keys.append("|".join(map(str, (*cell, arm))))
                seed += 1  # no seed used twice
    a_jobs = [(seed + i, u) for i, u in enumerate(np.repeat(A_U, A_SEEDS))]
    raw = {}
    with Pool(WORKERS) as pool:
        ra = np.array(pool.map(rogers_job, a_jobs, chunksize=1)).reshape(len(A_U), A_SEEDS, 2)
        for i, (k, x) in enumerate(zip(keys, pool.imap(world_job, jobs, chunksize=8))):
            raw.setdefault(k, []).append(x)
            if i % 2000 == 0:
                print(f"{i}/{len(jobs)} {time.time() - t:.0f}s", flush=True)
    wi = A["b"] * (1 - A["c"])
    part_a = [dict(u=u, theory=rogers_equilibrium(u, A["c"], A["s"]), share=x[:, 0].mean(),
                   fitness_gap_over_b=(x[:, 1].mean() - 1 - wi) / A["b"]) for u, x in zip(A_U, ra)]
    gate = part_a_ok(part_a)
    full = sum(x[-1] for v in raw.values() for x in v)
    extinct = sum(x[COLS.index("n_min")] == 0 for v in raw.values() for x in v)
    cells = {}
    for cell in CELLS:
        r = {arm: np.array([x[:-1] for x in raw["|".join(map(str, (*cell, arm)))]]) for arm in list(ARMS) + list(INTROS)}
        cells["|".join(map(str, cell))] = judge_cell(r)
    primary = cells["|".join(map(str, PRIMARY))]
    n_pass = sum(x["passed"] for x in cells.values())
    verdict = decide(gate, full, extinct, primary["passed"], n_pass)
    (OUT / "results.json").write_text(json.dumps(dict(columns=COLS + ["full"], raw=raw, part_a=ra.tolist())))
    (OUT / "verdict.json").write_text(json.dumps(
        dict(verdict=verdict, part_a=part_a, part_a_gate=gate, runs_full=full, runs_extinct=int(extinct),
             settings_passed=n_pass, cells=cells, seconds=time.time() - t), indent=1))
    print(verdict, n_pass, f"{time.time() - t:.0f}s")


if __name__ == "__main__":
    os.environ.setdefault("NUMBA_NUM_THREADS", "1")
    main()
