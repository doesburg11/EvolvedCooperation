"""Run step 1 or 2 of PREREG.md, or step 3 of PREREG_STEP3.md, and write the registered verdict.

    python -m ecological_models.altruistic_punishment.run step1 --out ecological_models/altruistic_punishment/data/step1
    python -m ecological_models.altruistic_punishment.run step2 --out ecological_models/altruistic_punishment/data/step2 \
        --step1-verdict ecological_models/altruistic_punishment/data/step1/verdict.json
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import sys
import time
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")

import numpy as np  # noqa: E402

from ecological_models.altruistic_punishment.model import Params, simulate  # noqa: E402

SEEDS = range(20)
KILL_AFTER = 32
KILL_HOURS = 4.0


def step1_tasks() -> list[tuple[str, Params, int]]:
    tasks = []
    for n in (4, 8, 16, 32, 64, 128):
        for arm in ("PUN", "NOPUN"):
            prm = Params(n=n) if arm == "PUN" else Params(n=n, p=0.0, k=0.0)
            tasks += [(f"{arm}_n{n}", prm, s) for s in SEEDS]
    tasks += [("FIX_n32", Params(n=32, fixed_cost=True), s) for s in SEEDS]
    return tasks


def step2_params(arm: str, start: str, n: int) -> Params:
    if arm == "P2":
        return Params(n=n, commons=True, start=start)
    if arm == "X2":
        return Params(n=n, commons=True, start=start, p=0.0, k=0.0)
    if arm == "Z2":
        return Params(n=n, commons=True, start=start, coin_conflict=True)
    if arm == "N2":
        return Params(n=n, commons=True, start=start, aD=0.25, p=0.0, k=0.0, coin_conflict=True)
    raise ValueError(arm)


def step2_cells() -> list[tuple[str, str, int]]:
    cells = [(a, s, 32) for a in ("P2", "X2", "N2") for s in ("common", "foothold")]  # primary
    cells += [("Z2", s, 32) for s in ("common", "foothold")]
    cells += [(a, "allD", 32) for a in ("P2", "X2")]
    cells += [(a, s, n) for n in (8, 64) for a in ("P2", "X2") for s in ("common", "foothold")]
    return cells


def step2_tasks() -> list[tuple[str, Params, int]]:
    tasks = []
    for arm, start, n in step2_cells():
        tasks += [(f"{arm}_{start}_n{n}", step2_params(arm, start, n), s) for s in SEEDS]
    return tasks


def step3_params(arm: str, start: str, n: int, m: float = 0.01) -> Params:
    base = dict(n=n, commons=True, births=True, start=start, m=m)
    if arm == "P3":
        return Params(**base)
    if arm == "X3":
        return Params(**base, p=0.0, k=0.0)
    if arm == "Z3":
        return Params(**base, coin_conflict=True)
    if arm == "N3":
        return Params(**base, aD=0.25, p=0.0, k=0.0, coin_conflict=True)
    raise ValueError(arm)


def step3_cells() -> list[tuple[str, str, int, float]]:
    cells = [(a, s, 32, 0.01) for a in ("P3", "X3", "N3") for s in ("common", "foothold")]  # primary
    cells += [("Z3", s, 32, 0.01) for s in ("common", "foothold")]
    cells += [(a, "allD", 32, 0.01) for a in ("P3", "X3")]
    cells += [(a, s, n, 0.01) for n in (8, 64) for a in ("P3", "X3") for s in ("common", "foothold")]
    cells += [(a, "common", 32, 0.05) for a in ("P3", "X3")]
    return cells


def step3_tasks() -> list[tuple[str, Params, int]]:
    tasks = []
    for c, (arm, start, n, m) in enumerate(step3_cells()):
        name = f"{arm}_{start}_n{n}" + ("_m05" if m == 0.05 else "")
        # own random streams per cell: seed s of cell number c is 1000 * c + s
        tasks += [(name, step3_params(arm, start, n, m), 1000 * c + s) for s in SEEDS]
    return tasks


def _work(task):
    cell, prm, seed = task
    t0 = time.time()
    res = simulate(prm, seed)
    res["cell"], res["seed"], res["secs"] = cell, seed, time.time() - t0
    return res


def run(tasks, out: Path, workers: int) -> list[dict]:
    tasks = list(tasks)
    np.random.default_rng(12345).shuffle(tasks)  # fixed order, representative early runs for the kill rule
    t0 = time.time()
    results = []
    with Pool(workers) as pool, open(out / "partial.jsonl", "w") as part:
        for i, res in enumerate(pool.imap_unordered(_work, tasks), 1):
            results.append(res)
            part.write(json.dumps({k: v for k, v in res.items() if k != "series"}) + "\n")
            part.flush()
            if i == KILL_AFTER:
                projected_h = (time.time() - t0) * len(tasks) / KILL_AFTER / 3600
                print(f"after {i} runs: projected {projected_h:.2f} h", flush=True)
                if projected_h > KILL_HOURS:
                    pool.terminate()
                    (out / "NO_VERDICT_COMPUTE.txt").write_text(f"projected {projected_h:.2f} h > {KILL_HOURS} h\n")
                    sys.exit("kill rule: NO VERDICT (compute)")
            if i % 40 == 0:
                print(f"{i}/{len(tasks)} runs, {time.time() - t0:.0f} s", flush=True)
    print(f"done: {len(tasks)} runs in {time.time() - t0:.0f} s", flush=True)
    return results


def save(results: list[dict], out: Path) -> None:
    results.sort(key=lambda r: (r["cell"], r["seed"]))
    keys = ["cell", "seed", "coop", "fC", "fP", "fD", "fP_end", "fD_end", "grass", "conflicts", "birth_rate", "secs"]
    with open(out / "runs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in results:
            w.writerow({k: r[k] for k in keys})
    cells = sorted({r["cell"] for r in results})
    np.savez_compressed(
        out / "series.npz",
        **{c: np.stack([r["series"] for r in results if r["cell"] == c]) for c in cells},
        columns=np.array(["fC", "fP", "fD", "grass"]),
    )


def by_cell(results: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in results:
        out.setdefault(r["cell"], []).append(r)
    return out


def mean(rows, key):
    return float(np.mean([r[key] for r in rows]))


def judge_step1(results: list[dict]) -> dict:
    cells = by_cell(results)
    co = {c: mean(rows, "coop") for c, rows in cells.items()}
    r1 = co["NOPUN_n4"] >= co["NOPUN_n32"] + 0.1 and all(co[f"NOPUN_n{n}"] <= 0.3 for n in (32, 64, 128))
    r2 = all(co[f"PUN_n{n}"] >= 0.5 and co[f"PUN_n{n}"] - co[f"NOPUN_n{n}"] >= 0.3 for n in (32, 64))
    return {
        "mean_coop": co,
        "mean_fP": {c: mean(rows, "fP") for c, rows in cells.items()},
        "R1": bool(r1),
        "R2": bool(r2),
        "verdict": "REPLICATED" if r1 and r2 else "NOT REPLICATED",
    }


def judge_step2(results: list[dict], tag: str = "2") -> dict:
    """Registered verdict of the commons steps: tag "2" (imitation) or "3" (births)."""
    cells = by_cell(results)
    P_, X_, N_ = f"P{tag}", f"X{tag}", f"N{tag}"
    d_ref = {st: mean(cells[f"{N_}_{st}_n32"], "fD") for st in ("common", "foothold")}

    def ref_for(cell):
        return d_ref["foothold" if "_foothold_" in cell else "common"]

    def out_ok(r, ref):  # keeps defectors out
        return r["fD"] <= ref - 0.1 and r["fD_end"] <= ref - 0.1

    def pun_ok(r):  # keeps punishment
        return r["fP"] >= 0.25 and r["fP_end"] >= 0.25

    def keeps(cell):
        ref = ref_for(cell)
        return sum(out_ok(r, ref) for r in cells[cell])

    l2a = sum(out_ok(r, d_ref["common"]) and pun_ok(r) for r in cells[f"{P_}_common_n32"])
    l2c = keeps(f"{X_}_common_n32")
    l1p = keeps(f"{P_}_foothold_n32")
    l1x = keeps(f"{X_}_foothold_n32")
    met2 = l2a >= 15 and l2c <= 5
    met1 = l1p >= 15 and l1x <= 5
    if met2:
        v2 = "MET"
    elif l2a >= 15:
        v2 = f"NOT MET under this screen (control also keeps defectors out in {l2c}/20)"
    else:
        v2 = "NOT MET"
    brng = np.random.default_rng(0)
    if tag == "2":  # cells share seeds: paired by seed
        p2 = {r["seed"]: r["fD"] for r in cells["P2_common_n32"]}
        x2 = {r["seed"]: r["fD"] for r in cells["X2_common_n32"]}
        diff = np.array([p2[s] - x2[s] for s in sorted(p2)])
        boot = brng.choice(diff, size=(10000, diff.size)).mean(axis=1)
        dmean = float(diff.mean())
    else:  # independent streams per cell: unpaired
        pv = np.array([r["fD"] for r in cells[f"{P_}_common_n32"]])
        xv = np.array([r["fD"] for r in cells[f"{X_}_common_n32"]])
        boot = (brng.choice(pv, size=(10000, pv.size)).mean(axis=1)
                - brng.choice(xv, size=(10000, xv.size)).mean(axis=1))
        dmean = float(pv.mean() - xv.mean())
    extra = {}
    if tag == "3":
        br = mean(cells["P3_common_n32"], "birth_rate")
        d_ref_end = {st: mean(cells[f"N3_{st}_n32"], "fD_end") for st in ("common", "foothold")}
        extra = {
            "D_ref_end": d_ref_end,
            "V1_neutral_D_in_0.30_0.37": bool(all(0.30 <= v <= 0.37
                                                  for v in list(d_ref.values()) + list(d_ref_end.values()))),
            "V2_birth_rate_P3_common": br,
            "V2_in_0.35_0.65": bool(0.35 <= br <= 0.65),
            "mean_birth_rate": {c: mean(rows, "birth_rate") for c, rows in cells.items()},
        }
        if not extra["V1_neutral_D_in_0.30_0.37"]:
            v2 = "INVALID (V1: neutral reference not at the three-type balance)"
            met1 = None
    return {
        **extra,
        "D_ref": d_ref,
        "keeps_defectors_out": {c: keeps(c) for c in cells},
        "keeps_punishment": {c: sum(pun_ok(r) for r in rows) for c, rows in cells.items()},
        "mean_coop": {c: mean(rows, "coop") for c, rows in cells.items()},
        "mean_fD": {c: mean(rows, "fD") for c, rows in cells.items()},
        "mean_fP": {c: mean(rows, "fP") for c, rows in cells.items()},
        "mean_fC": {c: mean(rows, "fC") for c, rows in cells.items()},
        "mean_grass": {c: mean(rows, "grass") for c, rows in cells.items()},
        f"fD_{P_}_minus_{X_}_common": {"mean": dmean,
                                       "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]},
        "level2": {f"a_{P_}_out_and_punish": l2a, f"c_{X_}_out": l2c, "verdict": v2},
        "level1_foothold": {f"{P_}_out": l1p, f"{X_}_out": l1x,
                            "verdict": "INVALID" if met1 is None else ("MET" if met1 else "NOT MET")},
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["step1", "step2", "step3"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=30)
    ap.add_argument("--step1-verdict", type=Path, help="step 1 verdict.json (required for step2 and step3)")
    args = ap.parse_args(argv)
    if args.step in ("step2", "step3"):
        if args.step1_verdict is None or not args.step1_verdict.exists():
            sys.exit(f"{args.step} needs --step1-verdict pointing at step 1's verdict.json")
        if json.loads(args.step1_verdict.read_text()).get("verdict") != "REPLICATED":
            sys.exit(f"step 1 was not REPLICATED; {args.step} is not run (PREREG.md)")
    if args.out.exists():
        sys.exit(f"{args.out} exists; refusing to overwrite")
    args.out.mkdir(parents=True)
    tasks = {"step1": step1_tasks, "step2": step2_tasks, "step3": step3_tasks}[args.step]()
    meta = {
        "step": args.step,
        "runs": len(tasks),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "params_example": tasks[0][1].as_dict(),
        "started": time.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }
    (args.out / "meta.json").write_text(json.dumps(meta, indent=2))
    results = run(tasks, args.out, args.workers)
    save(results, args.out)
    if args.step == "step1":
        verdict = judge_step1(results)
    else:
        verdict = judge_step2(results, tag=args.step[-1])
    (args.out / "verdict.json").write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()
