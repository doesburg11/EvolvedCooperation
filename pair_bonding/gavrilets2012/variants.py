"""Step 2 (PREREG2.md): does one of two open choices explain why the rebuild is slower than the paper?

Variants, each one change from the rebuild:
  sum    the trait is the sum of the two gene copies (same as twice the mutation width)
  group  productive groups fill more places with their sons (group_competition=True)
  base   the rebuild itself; only its engine check is run again, from the paper's starting values

    ./.conda/bin/python -m pair_bonding.gavrilets2012.variants           # run what is missing, then judge
    ./.conda/bin/python -m pair_bonding.gavrilets2012.variants --judge   # verdict only

Runs go to data/variants/<variant>/, the verdict to data/verdict_variants.json.
"""

import json
import sys
from multiprocessing import Pool

import numpy as np

from pair_bonding.gavrilets2012 import analyze
from pair_bonding.gavrilets2012 import check_against_paper as paper
from pair_bonding.gavrilets2012 import config as C
from pair_bonding.gavrilets2012.model import simulate

OUT = analyze.DATA / "variants"
WORKERS = 20
VARIANTS = {
    "base": dict(mut_w=C.MUT_W, group_competition=False),
    "sum": dict(mut_w=2 * C.MUT_W, group_competition=False),
    "group": dict(mut_w=C.MUT_W, group_competition=True),
}
ENGINE_P_INITS = (0.1, 0.9)                 # read from the paper's Figure S3
ENGINE_SEEDS = tuple(range(100, 110))
ENGINE_RECORD_EVERY = 10

# ---- Registered bars.
ENGINE_MIN_RUNS = 16                        # of the 20 runs of an engine setting (10 per start)
SPEED = (("S3a", "p_above_0.5"), ("S3a", "p_above_0.8"), ("B", "f_above_0.25"),
         ("B", "f_above_0.65"), ("D", "f_above_0.25"), ("D", "f_above_0.65"))
SPEED_MIN = 4                               # of the 6 times inside the range of the 10 seeds,
SPEED_MIN_PER_SETTING = 1                   # and at least this many of the 2 of each setting


def jobs():
    """(variant, arm, seed, settings); the long runs of groups of 16 first."""
    out = []
    for arm in sorted(paper.PANELS.values(), key=lambda a: -C.MAIN_ARMS[a]["N"]):
        for variant in ("sum", "group"):
            for seed in C.MAIN_SEEDS:
                q = dict(C.MAIN_BASE, **C.MAIN_ARMS[arm], record_every=C.RECORD_EVERY)
                out.append((variant, arm, seed, dict(q, **VARIANTS[variant])))
    for variant, change in VARIANTS.items():
        for arm, extra in C.ENGINE_ARMS.items():
            for p_init in ENGINE_P_INITS:
                for seed in ENGINE_SEEDS:
                    q = dict(C.ENGINE_BASE, **extra, p_init=p_init,
                             record_every=ENGINE_RECORD_EVERY)
                    out.append((variant, f"{arm}_pinit{p_init}", seed, dict(q, **change)))
    return out


def run_one(job):
    variant, arm, seed, q = job
    path = OUT / variant / f"{arm}_seed{seed}.npz"
    if path.exists():
        return str(path)
    t, p_rank, f, B, P, filled, male_p, fem_f = simulate(
        seed, C.G, q["N"], q["alpha"], q["beta"], q["gamma"], q["sigma"], q["omega"], q["eps"],
        C.MU, q["mut_w"], q["generations"], q["record_every"], q["rank_dependent"],
        q["f_evolves"], q["p_init"], q["f_init"], q["group_competition"])
    hist_p = np.histogram(male_p, bins=20, range=(0.0, 1.0))[0]
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, t=t, p_rank=p_rank, f=f, B=B, P=P, filled=filled,
                        final_hist_p=hist_p, variant=variant, arm=arm, seed=seed,
                        settings=json.dumps(dict(q, G=C.G, mu=C.MU), sort_keys=True))
    tmp.rename(path)
    return str(path)


def load(job):
    """One run; refused unless it is complete and was made with the registered settings."""
    variant, arm, seed, q = job
    path = OUT / variant / f"{arm}_seed{seed}.npz"
    with np.load(path) as z:
        run = {k: z[k] for k in z.files}
    if (json.loads(str(run["settings"])) != json.loads(json.dumps(dict(q, G=C.G, mu=C.MU)))
            or (str(run["variant"]), str(run["arm"]), int(run["seed"])) != (variant, arm, seed)
            or not np.array_equal(run["t"], np.arange(0, q["generations"] + 1, q["record_every"]))):
        raise ValueError(f"{path}: not the registered run")
    return run


def inside(value, times):
    """Is the paper's time within the range of the runs? A run that never gets there is later."""
    v = [np.inf if x is None else x for x in times]
    return bool(min(v) <= value <= max(v))


def judge(main_runs, engine_runs, paper_times):
    """main_runs: arm -> list of runs; engine_runs: engine arm -> start -> list of runs."""
    out = dict(engine={}, arms={}, speed={})
    for arm, by_start in engine_runs.items():
        lo, hi = analyze.ENGINE_BANDS[arm]
        ends = {str(s): [float(r["p_rank"][-1].mean()) for r in runs]
                for s, runs in by_start.items()}
        n = sum(lo <= p <= hi for v in ends.values() for p in v)      # not rounded
        out["engine"][arm] = dict(mean_p_at_4000=ends, n_in_band=n, met=n >= ENGINE_MIN_RUNS)
    for panel, arm in paper.PANELS.items():
        rows = []
        for r in main_runs[arm]:
            m = analyze.tail_means(r)
            if arm in analyze.SHIFT:
                th = analyze.SHIFT[arm]
                ok = m["p"] > th["p_min"] and m["f"] > th["f_min"]
            else:
                ok = m["p"] < analyze.NO_SHIFT["p_max"] and m["f"] < analyze.NO_SHIFT["f_max"]
            rows.append(dict(p=round(m["p"], 4), f=round(m["f"], 3), counts=bool(ok),
                             **paper.describe(r["t"], r["f"], r["p_rank"])))
        n = sum(x["counts"] for x in rows)
        out["arms"][panel] = dict(runs=rows, n_count=n, met=n >= analyze.MAIN_MIN_SEEDS)
    # p worked out from average fertility, as for the paper's curve (check_against_paper.figure_s3a).
    fertility_p = [(r["t"], r["B"] ** (1 / 3) - 1) for r in engine_runs["S3_gamma08"][0.1]]
    for panel, key in SPEED:
        if panel == "S3a":
            times = [paper.first_above(t, p, float(key.split("_")[-1])) for t, p in fertility_p]
        else:
            times = [x[key] for x in out["arms"][panel]["runs"]]
        median = float(np.median([np.inf if x is None else x for x in times]))
        out["speed"][f"{panel} {key}"] = dict(
            paper=paper_times[panel][key], here=times, inside=inside(paper_times[panel][key], times),
            median_over_paper=round(median / paper_times[panel][key], 2) if np.isfinite(median) else None)
    out["engine_met"] = all(x["met"] for x in out["engine"].values())
    out["arms_met"] = all(x["met"] for x in out["arms"].values())
    out["n_speed_inside"] = sum(x["inside"] for x in out["speed"].values())
    per_setting = [sum(x["inside"] for k, x in out["speed"].items() if k.split()[0] == panel)
                   for panel in ("S3a", "B", "D")]
    out["speed_met"] = (out["n_speed_inside"] >= SPEED_MIN
                        and min(per_setting) >= SPEED_MIN_PER_SETTING)
    out["meets_the_repair_criteria"] = out["engine_met"] and out["arms_met"] and out["speed_met"]
    return out


def verdict():
    known = {(j[0], j[1], j[2]): j for j in jobs()}
    paper_times = {k: v["paper"] for k, v in paper.figure1().items()}
    paper_times["S3a"] = paper.figure_s3a()["paper"]
    result = {}
    for variant in VARIANTS:
        if variant == "base":               # the registered runs of step 1
            main = {arm: [analyze.load("main", arm, s, dict(C.MAIN_BASE, **C.MAIN_ARMS[arm]))
                          for s in C.MAIN_SEEDS] for arm in paper.PANELS.values()}
        else:
            main = {arm: [load(known[variant, arm, s]) for s in C.MAIN_SEEDS]
                    for arm in paper.PANELS.values()}
        engine = {arm: {s: [load(known[variant, f"{arm}_pinit{s}", k]) for k in ENGINE_SEEDS]
                        for s in ENGINE_P_INITS} for arm in C.ENGINE_ARMS}
        result[variant] = judge(main, engine, paper_times)
    (analyze.DATA / "verdict_variants.json").write_text(json.dumps(result, indent=1) + "\n")
    for variant, v in result.items():
        print("\n==", variant, "meets the repair criteria:", v["meets_the_repair_criteria"])
        for arm, x in v["engine"].items():
            print("  ", arm, "in band", x["n_in_band"], "of 20, met", x["met"],
                  {k: [round(p, 3) for p in v] for k, v in x["mean_p_at_4000"].items()})
        for panel, x in v["arms"].items():
            print("  ", panel, "seeds that count", x["n_count"], "met", x["met"],
                  "p", [r["p"] for r in x["runs"]], "f", [r["f"] for r in x["runs"]])
        for name, x in v["speed"].items():
            print("  ", name, "paper", x["paper"], "here", x["here"], "inside", x["inside"],
                  "median / paper", x["median_over_paper"])
    return result


if __name__ == "__main__":
    if "--judge" not in sys.argv:
        simulate(0, 4, 4, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 1e-3, 0.05, 2, 1, True, True, 0.0, 0.0, True)
        with Pool(WORKERS) as pool:
            for done in pool.imap_unordered(run_one, jobs()):
                print(done, flush=True)
    verdict()
