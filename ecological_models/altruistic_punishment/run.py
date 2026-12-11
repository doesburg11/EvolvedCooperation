"""Run step 1 or step 2 of PREREG.md and write the registered verdict.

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
    keys = ["cell", "seed", "coop", "fC", "fP", "fD", "fP_end", "fD_end", "grass", "conflicts", "secs"]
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


def judge_step2(results: list[dict]) -> dict:
    cells = by_cell(results)
    d_ref = {st: mean(cells[f"N2_{st}_n32"], "fD") for st in ("common", "foothold")}

    def ref_for(cell):
        return d_ref["foothold" if "_foothold_" in cell else "common"]

    def out_ok(r, ref):  # keeps defectors out
        return r["fD"] <= ref - 0.1 and r["fD_end"] <= ref - 0.1

    def pun_ok(r):  # keeps punishment
        return r["fP"] >= 0.25 and r["fP_end"] >= 0.25

    def keeps(cell):
        ref = ref_for(cell)
        return sum(out_ok(r, ref) for r in cells[cell])

    l2a = sum(out_ok(r, d_ref["common"]) and pun_ok(r) for r in cells["P2_common_n32"])
    l2c = keeps("X2_common_n32")
    l1p = keeps("P2_foothold_n32")
    l1x = keeps("X2_foothold_n32")
    met2 = l2a >= 15 and l2c <= 5
    met1 = l1p >= 15 and l1x <= 5
    if met2:
        v2 = "MET"
    elif l2a >= 15:
        v2 = f"NOT MET under this screen (control also keeps defectors out in {l2c}/20)"
    else:
        v2 = "NOT MET"
    p2 = {r["seed"]: r["fD"] for r in cells["P2_common_n32"]}
    x2 = {r["seed"]: r["fD"] for r in cells["X2_common_n32"]}
    diff = np.array([p2[s] - x2[s] for s in sorted(p2)])
    boot = np.random.default_rng(0).choice(diff, size=(10000, diff.size)).mean(axis=1)
    return {
        "D_ref": d_ref,
        "keeps_defectors_out": {c: keeps(c) for c in cells},
        "keeps_punishment": {c: sum(pun_ok(r) for r in rows) for c, rows in cells.items()},
        "mean_coop": {c: mean(rows, "coop") for c, rows in cells.items()},
        "mean_fD": {c: mean(rows, "fD") for c, rows in cells.items()},
        "mean_fP": {c: mean(rows, "fP") for c, rows in cells.items()},
        "mean_fC": {c: mean(rows, "fC") for c, rows in cells.items()},
        "mean_grass": {c: mean(rows, "grass") for c, rows in cells.items()},
        "fD_P2_minus_X2_common": {"mean": float(diff.mean()),
                                  "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]},
        "level2": {"a_P2_out_and_punish": l2a, "c_X2_out": l2c, "verdict": v2},
        "level1_foothold": {"P2_out": l1p, "X2_out": l1x, "verdict": "MET" if met1 else "NOT MET"},
    }


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["step1", "step2"])
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=30)
    ap.add_argument("--step1-verdict", type=Path, help="step 1 verdict.json (required for step2)")
    args = ap.parse_args(argv)
    if args.step == "step2":
        if args.step1_verdict is None or not args.step1_verdict.exists():
            sys.exit("step2 needs --step1-verdict pointing at step 1's verdict.json")
        if json.loads(args.step1_verdict.read_text()).get("verdict") != "REPLICATED":
            sys.exit("step 1 was not REPLICATED; step 2 is not run (PREREG.md)")
    if args.out.exists():
        sys.exit(f"{args.out} exists; refusing to overwrite")
    args.out.mkdir(parents=True)
    tasks = step1_tasks() if args.step == "step1" else step2_tasks()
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
    verdict = judge_step1(results) if args.step == "step1" else judge_step2(results)
    (args.out / "verdict.json").write_text(json.dumps(verdict, indent=2))
    print(json.dumps(verdict, indent=2))


if __name__ == "__main__":
    main()
