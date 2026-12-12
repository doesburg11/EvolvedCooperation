"""Run step 1 of PREREG.md (Pepper & Smuts 2000 replication) and write the registered verdict.

    python -m ecological_models.restrained_grazing.run step1 --out ecological_models/restrained_grazing/data/step1
    python -m ecological_models.restrained_grazing.run smoke
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import platform
import random
import sys
import time
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402

from ecological_models.restrained_grazing.model import Params, simulate  # noqa: E402

WORKERS = 30
KILL_AFTER = 100
KILL_HOURS = 6.0

# Source tables (PREREG.md): rows w = 1..10, columns g = 1..10; 1 fixed, 0 lost, None both extinct.
_X = None
TABLE2 = [
    [0] + [_X] * 9,
    [0, 0, 0] + [_X] * 7,
    [0, 0, 1, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 1, 1, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 1, 1, 1, 1, 1],
    [0, 0, 0, 0, 0, 0, 0, 1, 1, 1],
] + [[0] * 10 for _ in range(4)]
TABLE3 = [row[:] for row in TABLE2]
TABLE3[4] = [0] * 9 + [1]  # w = 5: the 0.1 cell at g = 9 counts as lost
TABLE3[5] = [0] * 10
DIFF_CELLS = [(5, g) for g in (6, 7, 8, 9)] + [(6, g) for g in (8, 9, 10)]

ARMS = {"T2": 1, "T3": 2, "U_mixed": 3, "U_R": 4, "U_D": 5, "V2_R": 6, "V2_D": 7, "V3_R": 8, "V3_D": 9}


def cell_index(w: int, g: int) -> int:
    return (w - 1) * 10 + (g - 1)


def seed_of(arm: str, cell: int, s: int) -> int:
    return 100_000 * ARMS[arm] + 1_000 * cell + s


def tasks() -> list[tuple[str, int, int, int, Params]]:
    out = []
    for w in range(1, 11):
        for g in range(1, 11):
            base = Params(w=w, g=g)
            for s in range(10):
                out.append(("T2", w, g, s, base))
                out.append(("T3", w, g, s, replace(base, random_placement=True)))
            for s in range(5):
                for place, arm in ((False, "V2"), (True, "V3")):
                    out.append((f"{arm}_R", w, g, s, replace(base, random_placement=place, n_unrestrained=0,
                                                            n_restrained=40)))
                    out.append((f"{arm}_D", w, g, s, replace(base, random_placement=place, n_restrained=0,
                                                            n_unrestrained=40)))
    uni = Params(w=1, g=0)
    for s in range(20):
        out.append(("U_mixed", 1, 0, s, uni))
        out.append(("U_R", 1, 0, s, replace(uni, n_unrestrained=0, n_restrained=40)))
        out.append(("U_D", 1, 0, s, replace(uni, n_restrained=0, n_unrestrained=40)))
    return out


def _one(task):
    arm, w, g, s, prm = task
    ci = 0 if arm.startswith("U") else cell_index(w, g)
    t0 = time.time()
    res = simulate(prm, seed_of(arm, ci, s))
    res.update(arm=arm, w=w, g=g, seed=s, secs=time.time() - t0)
    return res


def seed_class(r: dict) -> str:
    """R8."""
    if r["extinct"]:
        return "extinct"
    if not r["R_alive_end"] and r["U_alive_end"]:
        return "low"
    f = r["final_freq"]
    if f >= 0.95:
        return "high"
    if f <= 0.05:
        return "low"
    return "intermediate"


def cell_class(classes: list[str]) -> str:
    """R9, over all seeds of the cell."""
    if classes.count("high") >= 6:
        return "fixed"
    if classes.count("low") >= 6:
        return "lost"
    if classes.count("extinct") >= 5:
        return "extinct"
    return "mixed"


def judge(results: list[dict]) -> dict:
    by = {}
    for r in results:
        by.setdefault((r["arm"], r["w"], r["g"]), []).append(r)
    cells = {}
    for arm in ("T2", "T3"):
        for w in range(1, 11):
            for g in range(1, 11):
                rs = by[(arm, w, g)]
                cl = [seed_class(r) for r in rs]
                cells[(arm, w, g)] = {
                    "class": cell_class(cl),
                    "high": cl.count("high"),
                    "low": cl.count("low"),
                    "extinct": cl.count("extinct"),
                    "true_fixation": sum(1 for r in rs if not r["extinct"] and not r["U_alive_end"]),
                    "median_freq": float(np.nanmedian([r["final_freq"] for r in rs])) if any(
                        not r["extinct"] for r in rs) else None,
                }

    def agree(arm, table, want):
        src = [(w, g) for w in range(1, 11) for g in range(1, 11) if table[w - 1][g - 1] == want]
        cls = "fixed" if want == 1 else "lost"
        return sum(cells[(arm, w, g)]["class"] == cls for w, g in src), len(src)

    u = [seed_class(r) for r in by[("U_mixed", 1, 0)]]
    non_ext = [c for c in u if c != "extinct"]
    c1_low = u.count("low")
    c1 = (len(non_ext) > 0 and c1_low >= 0.9 * len(non_ext) and c1_low >= 15)
    ur = by[("U_R", 1, 0)]
    ud = by[("U_D", 1, 0)]
    c2_n = sum(not r["extinct"] for r in ur)
    c3 = agree("T2", TABLE2, 1)
    c4 = agree("T2", TABLE2, 0)
    c5 = agree("T3", TABLE3, 1)
    c6 = agree("T3", TABLE3, 0)
    hi2 = sum(cells[("T2", w, g)]["high"] for w, g in DIFF_CELLS)
    hi3 = sum(cells[("T3", w, g)]["high"] for w, g in DIFF_CELLS)
    crit = {
        "C1": {"met": bool(c1), "low": c1_low, "non_extinct": len(non_ext), "classes": u},
        "C2": {"met": c2_n >= 18, "pure_R_survived": c2_n, "of": len(ur)},
        "C3": {"met": c3[0] >= 16, "fixed": c3[0], "of": c3[1]},
        "C4": {"met": c4[0] >= 49, "lost": c4[0], "of": c4[1]},
        "C5": {"met": c5[0] >= 11, "fixed": c5[0], "of": c5[1]},
        "C6": {"met": c6[0] >= 55, "lost": c6[0], "of": c6[1]},
        "C7": {"met": hi3 < hi2, "high_T2": hi2, "high_T3": hi3},
    }
    verdict = "REPLICATED" if all(c["met"] for c in crit.values()) else "NOT REPLICATED"

    # reported, not judged
    viab = {}
    for w in range(1, 11):
        for g in range(1, 11):
            for v in ("V2", "V3"):
                viab[f"{v}_w{w}_g{g}"] = {
                    "R_survived": sum(not r["extinct"] for r in by[(f"{v}_R", w, g)]),
                    "D_survived": sum(not r["extinct"] for r in by[(f"{v}_D", w, g)]),
                }
    flags = []
    for arm, v in (("T2", "V2"), ("T3", "V3")):
        for w in range(1, 11):
            for g in range(1, 11):
                if cells[(arm, w, g)]["class"] == "fixed" and viab[f"{v}_w{w}_g{g}"]["D_survived"] <= 2:
                    flags.append(f"{arm} w{w} g{g}: pure-D extinction >= 3/5")
    ext_agree = {arm: sum((table[w - 1][g - 1] is None) == (cells[(arm, w, g)]["class"] == "extinct")
                          for w in range(1, 11) for g in range(1, 11))
                 for arm, table in (("T2", TABLE2), ("T3", TABLE3))}
    secs = {}
    for r in results:
        if "secs" in r:
            secs.setdefault(r["arm"], []).append(r["secs"])
    reported = {
        "runtime_per_arm_s": {k: {"mean": float(np.mean(v)), "total": float(np.sum(v))} for k, v in secs.items()},
        "fixed_cells": {arm: sum(c["class"] == "fixed" for k, c in cells.items() if k[0] == arm) for arm in ("T2", "T3")},
        "extinct_cell_agreement_of_100": ext_agree,
        "uniform_pure_D_survived": sum(not r["extinct"] for r in ud),
        "pure_D_flags": flags,
        "viability": viab,
    }
    return {"verdict": verdict, "criteria": crit, "reported": reported,
            "cells": {f"{a}_w{w}_g{g}": c for (a, w, g), c in cells.items()}}


def table_text(cells: dict, arm: str, key: str) -> str:
    lines = [f"{arm} {key}: rows w=1..10, cols g=1..10"]
    for w in range(1, 11):
        row = []
        for g in range(1, 11):
            c = cells[f"{arm}_w{w}_g{g}"]
            v = c[key]
            row.append({"fixed": "1", "lost": "0", "extinct": "*", "mixed": "m"}[v] if key == "class" else str(v))
        lines.append(f"w{w:<2} " + " ".join(f"{x:>2}" for x in row))
    return "\n".join(lines)


def run_all(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=False)
    todo = tasks()
    random.Random(12345).shuffle(todo)
    meta = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "n_tasks": len(todo), "python": sys.version,
            "platform": platform.platform(), "workers": WORKERS}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    results = []
    t0 = time.time()
    with Pool(WORKERS) as pool, open(out / "partial.jsonl", "w") as fh:
        for i, r in enumerate(pool.imap_unordered(_one, todo, chunksize=1), 1):
            series = r.pop("series")
            fh.write(json.dumps(r) + "\n")
            fh.flush()
            r["series"] = series
            results.append(r)
            if i == KILL_AFTER:
                proj = (time.time() - t0) / i * len(todo) / 3600
                print(f"{i} runs, projected {proj:.2f} h", flush=True)
                if proj > KILL_HOURS:
                    pool.terminate()
                    (out / "KILLED.txt").write_text(f"projected {proj:.2f} h > {KILL_HOURS} h\n")
                    sys.exit(2)
            if i % 500 == 0:
                print(f"{i}/{len(todo)} runs, {(time.time() - t0) / 60:.1f} min", flush=True)
    keys = ["arm", "w", "g", "seed", "L", "plants", "extinct", "final_freq", "nR_end", "nU_end", "R_alive_end",
            "U_alive_end", "mean_pop_window", "births", "deaths", "secs"]
    results.sort(key=lambda r: (r["arm"], r["w"], r["g"], r["seed"]))
    with open(out / "runs.csv", "w", newline="") as fh:
        wr = csv.DictWriter(fh, fieldnames=keys, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(results)
    keep = [r for r in results if r["arm"] in ("T2", "T3", "U_mixed")]
    np.savez_compressed(out / "series.npz",
                        **{f"{r['arm']}_w{r['w']}_g{r['g']}_s{r['seed']}": r["series"].astype(np.uint16) for r in keep})
    v = judge(results)
    v["minutes"] = (time.time() - t0) / 60
    (out / "verdict.json").write_text(json.dumps(v, indent=1))
    txt = "\n\n".join([table_text(v["cells"], a, k) for a in ("T2", "T3") for k in ("class", "high")])
    (out / "tables.txt").write_text(txt + "\n")
    (out / "partial.jsonl").unlink()
    print(json.dumps({"verdict": v["verdict"], "criteria": {k: {kk: vv for kk, vv in c.items() if kk != "classes"}
                                                            for k, c in v["criteria"].items()}}, indent=1))
    print(txt)


def smoke() -> None:
    prm = Params(w=4, g=5)
    t0 = time.time()
    simulate(replace(prm, steps=10), 0)  # compile
    t1 = time.time()
    simulate(prm, 1)
    print(f"compile {t1 - t0:.1f} s, one run (w=4, g=5, 10,000 steps) {time.time() - t1:.2f} s")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["step1", "smoke"])
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.stage == "smoke":
        smoke()
    else:
        run_all(a.out)


if __name__ == "__main__":
    main()
