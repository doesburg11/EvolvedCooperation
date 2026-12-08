"""Verdicts of the Gavrilets (2012) toy check against the pre-registered criteria (README.md).

Run from the repository root, after run.py:

    ./.conda/bin/python -m pair_bonding.gavrilets2012.analyze

Writes data/verdict_<step>.json and prints a table for each step whose runs are complete
(run.py already does this after each step).
"""

import json
from pathlib import Path

import numpy as np

from pair_bonding.gavrilets2012 import config as C

DATA = Path(__file__).parent / "data"

# ---- Registered thresholds.
ENGINE_BANDS = {"S3_gamma08": (0.78, 0.90), "S3_gamma06": (0.45, 0.70)}   # mean p at t = 4000
ENGINE_MIN_RUNS = 5                    # of the 6 runs of an arm
LAST_SHARE = 0.10                      # main runs: means over the last 10% of generations
NO_SHIFT = dict(p_max=0.10, f_max=0.25)                      # arms A and C
SHIFT = {"B_N8_large_variation": dict(p_min=0.50, f_min=0.50),
         "D_N16_large_variation": dict(p_min=0.40, f_min=0.40)}
RANK_BOTTOM_MIN = 0.70                 # mean p of the weaker half of the ranks
RANK_TOP_GAP = 0.10                    # the top rank's mean p is at least this far below it
MAIN_MIN_SEEDS = 8                     # of 10 seeds
E_F_MAX = 0.25                         # arm E: faithfulness stays low
E_P_GAP = 0.20                         # arm E: mean p at least this far below arm B's


def load(step, arm, seed, params):
    """Load one run and refuse it unless it is complete and was made with `params`."""
    path = DATA / step / f"{arm}_seed{seed}.npz"
    with np.load(path) as z:
        run = {k: z[k] for k in z.files}
    expect = dict(params, G=C.G, mu=C.MU, mut_w=C.MUT_W, record_every=C.RECORD_EVERY)
    for k, v in expect.items():
        if run[f"param_{k}"].item() != v:
            raise ValueError(f"{path}: {k} is {run[f'param_{k}'].item()}, expected {v}")
    if int(run["seed"]) != seed or str(run["arm"]) != arm:
        raise ValueError(f"{path}: arm or seed does not match the file name")
    t_expect = np.arange(0, params["generations"] + 1, C.RECORD_EVERY)
    if not np.array_equal(run["t"], t_expect) or t_expect[-1] != params["generations"]:
        raise ValueError(f"{path}: records are not complete")
    return run


def tail_means(run):
    T = int(run["t"][-1])
    tail = run["t"] > (1.0 - LAST_SHARE) * T          # records in (0.9 T, T]
    p_rank = run["p_rank"][tail].mean(axis=0)
    half = len(p_rank) // 2
    above = run["p_rank"] > 0.5                       # reported: when each rank first passes 0.5
    first_above = [int(run["t"][np.argmax(above[:, r])]) if above[:, r].any() else None
                   for r in range(above.shape[1])]
    return dict(p=float(p_rank.mean()), f=float(run["f"][tail].mean()),
                B=float(run["B"][tail].mean()), P=float(run["P"][tail].mean()),
                p_bottom_half=float(p_rank[:half].mean()), p_top_rank=float(p_rank[-1]),
                p_rank=[float(x) for x in p_rank], first_generation_p_above_half=first_above,
                final_p=float(run["p_rank"][-1].mean()), final_f=float(run["f"][-1]),
                sons_filled=int(run["filled"][0]), daughters_refilled=int(run["filled"][1]))


def engine_params(step, arm, p_init):
    params = dict(C.ENGINE_BASE, **C.ENGINE_ARMS[arm], p_init=p_init)
    if step == "engine_amended":
        params["generations"] = C.ENGINE_AMENDED_GENERATIONS
    elif step != "engine":
        raise ValueError(step)
    return params


def engine_verdict(step):
    """First check: mean p at the last generation. Amended check: mean over (0.9 T, T]."""
    out = {"arms": {}}
    for arm, (lo, hi) in ENGINE_BANDS.items():
        runs = []
        for p_init in C.ENGINE_P_INITS:
            for seed in C.ENGINE_SEEDS:
                r = load(step, f"{arm}_pinit{p_init}", seed, engine_params(step, arm, p_init))
                if step == "engine":
                    p = float(r["p_rank"][-1].mean())
                else:
                    p = tail_means(r)["p"]
                hist = r["final_hist_p"][0]            # 20 bins on [0, 1]; reported, not tested
                runs.append(dict(p_init=p_init, seed=seed, mean_p=p, in_band=bool(lo <= p <= hi),
                                 allele_hist=[int(x) for x in hist]))
        n_ok = sum(r["in_band"] for r in runs)
        out["arms"][arm] = dict(band=[lo, hi], runs=runs, n_in_band=n_ok,
                                met=bool(n_ok >= ENGINE_MIN_RUNS))
    out["met"] = all(a["met"] for a in out["arms"].values())
    return out


def main_verdict():
    out = {"arms": {}}
    for arm in C.MAIN_ARMS:
        seeds = []
        for seed in C.MAIN_SEEDS:
            m = tail_means(load("main", arm, seed, dict(C.MAIN_BASE, **C.MAIN_ARMS[arm])))
            m["seed"] = seed
            if arm in SHIFT:
                th = SHIFT[arm]
                m["shift"] = bool(m["p"] > th["p_min"] and m["f"] > th["f_min"])
                m["rank_pattern"] = bool(m["shift"] and m["p_bottom_half"] >= RANK_BOTTOM_MIN
                                         and m["p_top_rank"] <= m["p_bottom_half"] - RANK_TOP_GAP)
            elif arm.startswith(("A_", "C_")):
                m["no_shift"] = bool(m["p"] < NO_SHIFT["p_max"] and m["f"] < NO_SHIFT["f_max"])
            else:
                m["f_low"] = bool(m["f"] < E_F_MAX)
            seeds.append(m)
        a = dict(seeds=seeds, mean_p=float(np.mean([m["p"] for m in seeds])),
                 mean_f=float(np.mean([m["f"] for m in seeds])))
        if arm in SHIFT:
            a["n_shift"] = sum(m["shift"] for m in seeds)
            a["n_rank_pattern"] = sum(m["rank_pattern"] for m in seeds)
            a["met"] = bool(a["n_shift"] >= MAIN_MIN_SEEDS)
            a["rank_met"] = bool(a["n_rank_pattern"] >= MAIN_MIN_SEEDS)
        elif arm.startswith(("A_", "C_")):
            a["n_no_shift"] = sum(m["no_shift"] for m in seeds)
            a["met"] = bool(a["n_no_shift"] >= MAIN_MIN_SEEDS)
        else:
            a["n_f_low"] = sum(m["f_low"] for m in seeds)
        out["arms"][arm] = a
    arms = out["arms"]
    paper = ["A_N8_small_variation", "B_N8_large_variation", "C_N16_small_variation",
             "D_N16_large_variation"]
    out["R1_replication_met"] = all(arms[k]["met"] for k in paper)
    out["R2_rank_pattern_met"] = all(arms[k]["rank_met"] for k in SHIFT)
    e = arms["E_N8_large_variation_no_choice"]
    gap = arms["B_N8_large_variation"]["mean_p"] - e["mean_p"]
    e["p_gap_to_B"] = float(gap)
    out["H_choice_met"] = bool(e["n_f_low"] >= MAIN_MIN_SEEDS and gap >= E_P_GAP)
    return out


def write_verdict(step):
    verdict = main_verdict() if step == "main" else engine_verdict(step)
    (DATA / f"verdict_{step}.json").write_text(json.dumps(verdict, indent=1))
    for arm, a in verdict["arms"].items():
        if step != "main":
            print(arm, "band", a["band"], "in band", a["n_in_band"], "of", len(a["runs"]),
                  "mean p", [round(r["mean_p"], 3) for r in a["runs"]], "met", a["met"])
        else:
            print(arm, "mean p %.3f" % a["mean_p"], "mean f %.3f" % a["mean_f"],
                  {k: v for k, v in a.items() if k.startswith(("n_", "met", "rank_met", "p_gap"))})
            for m in a["seeds"]:
                print("   seed", m["seed"], "p %.3f f %.3f B %.3f bottom %.3f top %.3f" % (
                    m["p"], m["f"], m["B"], m["p_bottom_half"], m["p_top_rank"]))
    print({k: v for k, v in verdict.items() if k != "arms"}, flush=True)
    return verdict


if __name__ == "__main__":
    for step in ("engine", "engine_amended", "main"):
        if (DATA / step).exists():
            write_verdict(step)
