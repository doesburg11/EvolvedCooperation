"""Registered run of PREREG.md: long runs from all cheaters, a rare punisher, rare cheaters, verdict.

    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformity_after_cooperation.run --out ecological_models/conformity_after_cooperation/data/main
"""
from __future__ import annotations

import argparse
import csv
import json
import platform
import subprocess
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numba
import numpy as np
from scipy.stats import beta

from ecological_models.conformist_punishment.run import JOB, MARKS, RESIDENTS, cheating_matters, judge_combo
from ecological_models.conformity_after_cooperation import model as M

SEEDS, PERIODS, CAP, BUDGET_CPU_H = 60, 20_000, 200_000, 60.0
HELD_FROM = 10_000
MARK = 200  # periods at which growth is read
CELLS = {  # name -> (arm, share of copiers at the start)
    "M": ("M", 0.0), "RX": ("RX", 0.0), "N": ("N", 0.0), "R": ("R", 0.0), "P": ("P", 0.0), "MX": ("MX", 0.0), "MZ": ("MZ", 0.0),
    "MN": ("MN", 0.0), "PX": ("PX", 0.0), "M_start30": ("M", 0.3), "M_start100": ("M", 1.0),
}
TYPE = dict(D=M.D, H=M.H, P=M.P, C=M.C)
COMBOS = [  # part, arm, founder, trials
    ("arises", "P", "P", 100_000), ("arises", "RX", "P", 100_000), ("arises", "P", "C", 100_000),
    ("lasts", "M", "D", 200_000), ("lasts", "M", "H", 200_000), ("lasts", "RX", "D", 400_000), ("lasts", "RX", "H", 400_000),
    ("lasts", "R", "D", 100_000), ("lasts", "R", "H", 100_000), ("lasts", "MX", "D", 100_000), ("lasts", "MX", "H", 100_000),
    ("lasts", "PX", "D", 30_000), ("lasts", "PX", "H", 30_000), ("lasts", "MN", "D", 200_000),
]


def judge(jobs, c):
    """judge_combo with the growth mark of this test. Part 2 has one resident population, so all its jobs form one cluster."""
    if COMBOS[c][0] == "arises":
        jobs = [{**r, "j": r["j"] * RESIDENTS} for r in jobs]
    out = judge_combo(jobs, c)
    del out["kept_out"], out["takes_over"]  # these read the 50-period mark of the older test
    return out


def name(c):
    return "_".join(COMBOS[c][:3])


def job_long(task):
    cell, arm, copiers, seed, periods = task
    t0 = time.process_time()
    r = M.long_run(M.arm(arm), copiers, seed, periods)
    r.update(cell=cell, seed=seed, cpu=time.process_time() - t0)
    if cell != "resident":
        del r["state"]
    return r


RES = None


def init(res):
    global RES
    RES = res


def job_trials(task):
    c, j, cap, first_seed = task
    part, arm, founder, _ = COMBOS[c]
    t0 = time.process_time()
    prm = M.arm(arm)
    res = M.all_defectors(prm) if part == "arises" else RES[j % len(RES)]
    rows = [M.trial(prm, res, TYPE[founder], first_seed + 1_000_000 * c + i, cap, MARKS) for i in range(j * JOB, (j + 1) * JOB)]
    return dict(c=c, j=j, counts={k: sum(r[0] == k for r in rows) for k in ("I", "M", "lost", "censored")},
                sizes=np.sum([r[2] for r in rows], 0).tolist(), periods=int(sum(r[1] for r in rows)), cpu=time.process_time() - t0)


def cheaters(rows):
    return rows[:, 1] + rows[:, 3]


def holds(rows, bar):
    """Cheaters (D and H together) at or below the bar in every window from period 10,000 to the end."""
    return bool((cheaters(rows)[len(rows) * HELD_FROM // PERIODS:] <= bar).all())


def first_window(x, ok):
    """First of five windows in a row that all meet the condition (index), or None."""
    return next((i for i in range(len(x) - 4) if ok(x[i:i + 5]).all()), None)


def difference(x, y, seed):
    g = np.random.default_rng(seed)
    b = g.choice(x, (10_000, len(x))).mean(1) - g.choice(y, (10_000, len(y))).mean(1)
    return dict(mean=float(x.mean() - y.mean()), ci95=[float(v) for v in np.percentile(b, [2.5, 97.5])])


def order(rows, ref):
    """Cooperation first (cheaters 0.1 below the neutral share) or majority copiers first (half the population)?"""
    a, b = first_window(cheaters(rows), lambda z: z <= ref - 0.1), first_window(rows[:, 5], lambda z: z >= 0.5)
    return "neither" if a is None and b is None else "cooperation" if b is None or (a is not None and a < b) else "copiers" if a is None or b < a else "same"


def judge_long(cells: dict) -> dict:
    late = {c: np.array([cheaters(r)[len(r) // 2:].mean() for r in x]) for c, x in cells.items()}
    ref = float(late["N"].mean())
    k = {c: sum(holds(r, ref / 2) for r in x) for c, x in cells.items()}
    need, most = 0.75 * len(cells["M"]), 0.25 * len(cells["RX"])
    diff = difference(late["M"], late["R"], 0)
    copiers = {c: np.array([r[len(r) // 2:, 5].mean() for r in cells[c]]) for c in ("M", "R", "MN")}
    came_first = [order(r, ref) for r in cells["M"]]
    ok = 0.45 <= ref <= 0.55
    adds = bool(diff["ci95"][1] <= -0.05 and k["R"] < need) if ok and k["M"] >= need else None
    habit = [difference(copiers["M"], copiers[c], i) for i, c in enumerate(("R", "MN"), 1)]
    return dict(neutral_cheaters=ref, reference_valid=ok, bar=ref / 2, holds=k, L1=bool(k["M"] >= need), L2=bool(k["RX"] <= most),
                part="INCONCLUSIVE" if not ok else "PASSED" if k["M"] >= need and k["RX"] <= most else "FAILED",
                M_minus_R=diff, majority_copying_needed=adds,
                copiers_M_minus_R=habit[0], copiers_M_minus_MN=habit[1], habit_favoured=bool(min(h["ci95"][0] for h in habit) > 0),
                punishment_not_needed_in_the_long_run=bool(k["MX"] >= need) if ok else None,
                came_first_in_M={k: came_first.count(k) for k in ("cooperation", "copiers", "same", "neither")},
                late_means={c: dict(zip(("C", "D", "P", "H", "grass", "copiers"), np.mean([r[len(r) // 2:].mean(0) for r in x], 0).round(4).tolist()))
                            for c, x in cells.items()})


def rate(c: dict):
    """95% Clopper-Pearson bounds of the founder's fixation rate; censored trials counted as not fixed / fixed."""
    n, a, b = c["trials"], c["fixed"]["I"], c["fixed"]["I"] + c["fixed"]["censored"]
    return float(beta.ppf(0.025, a, n - a + 1)) if a else 0.0, float(beta.ppf(0.975, b + 1, n - b)) if b < n else 1.0


def state(c: dict, want: str) -> str:
    """want 'up': founder grows and fixes more than the marker. 'down': less, with at least 10 marker fixations."""
    lo, hi = c["growth"][MARK]["ci95"]
    if c["spoiled"]:
        return "INCONCLUSIVE"
    if want == "up":
        ok, sure = lo > 1 and c["p_more"] < 0.05, True
    else:
        ok, sure = hi < 1 and c["p_less"] < 0.05, c["enough"]
    return "PASSED" if ok and sure else "FAILED" if not ok and c["enough"] else "INCONCLUSIVE"


def merge(states) -> str:
    s = set(states)
    return "FAILED" if "FAILED" in s else "INCONCLUSIVE" if "INCONCLUSIVE" in s else "PASSED"


def verdict(long: dict, t: dict) -> dict:
    a = dict(A1_A2=state(t["arises_P_P"], "up"), A3=state(t["arises_RX_P"], "down"))
    b = {f"{arm}_{i}": state(t[f"lasts_{arm}_{i}"], w) for arm, w in (("M", "down"), ("RX", "up")) for i in "DH"}
    low = rate(t["arises_P_P"])[0]
    high = max(rate(t[f"lasts_M_{i}"])[1] for i in "DH")
    parts = dict(arises=merge(a.values()), lasts=merge(b.values()), long_run=long["part"],
                 punisher_fixes_more_than_cheaters="PASSED" if low > high else "FAILED")
    if all(v == "PASSED" for v in parts.values()):
        label = "level 1, dilemma"
    elif parts["lasts"] == parts["arises"] == "PASSED":
        label = "levels 2 and 3 separately, dilemma; not level 1"
    elif parts["lasts"] == "PASSED":
        label = "level 2, dilemma"
    elif parts["arises"] == "PASSED":
        label = "level 3, dilemma"
    else:
        label = "no level"
    return dict(label=label, parts=parts, arises=a, lasts=b, majority_copying_needed_for_the_long_run=long["majority_copying_needed"],
                **{k: long[k] for k in ("punishment_not_needed_in_the_long_run", "habit_favoured", "came_first_in_M")})


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=28)
    ap.add_argument("--pilot", action="store_true", help="few runs on other seeds, same world")
    o = ap.parse_args(argv)
    if o.out.exists():
        sys.exit(f"{o.out} exists; refusing to overwrite")
    seeds, base, kt, first_trial = (6, 8_000_000, 20, 20_000_000) if o.pilot else (SEEDS, 1_000_000, 1, 60_000_000)
    git = lambda *x: subprocess.run(["git", *x], capture_output=True, text=True).stdout.strip()  # noqa: E731
    here = Path(__file__).parent
    dirty = git("status", "--porcelain", "--", str(here), str(here.parent / "conformist_punishment"))
    if dirty and not o.pilot:
        sys.exit("uncommitted changes; commit first\n" + dirty)
    o.out.mkdir(parents=True)
    t0 = time.time()
    meta = dict(commit=git("rev-parse", "HEAD"), pilot=o.pilot, python=platform.python_version(), numpy=np.__version__, numba=numba.__version__,
                started=time.strftime("%Y-%m-%d %H:%M:%S %Z"))
    tasks = [("resident", "M", 0.0, base + 900_000 + s, PERIODS) for s in range(RESIDENTS)]
    tasks += [(c, a, f, base + 1000 * i + s, PERIODS) for i, (c, (a, f)) in enumerate(CELLS.items()) for s in range(seeds)]
    M.long_run(M.arm("M", N=2, n=4), 0.0, 0, 200)  # compile before the workers start
    cells: dict = {}
    with Pool(o.workers) as pool:
        for r in pool.imap_unordered(job_long, tasks):
            cells.setdefault(r["cell"], []).append(r)
    meta["cpu_h_long"] = sum(r["cpu"] for x in cells.values() for r in x) / 3600
    for x in cells.values():
        x.sort(key=lambda r: r["seed"])
    res = [(M.clean(r["state"][0], np.random.default_rng(r["seed"])), r["state"][1], r["state"][2]) for r in cells["resident"]]
    meta["residents"] = [dict(cheaters=round(float(cheaters(r["rows"])[-1]), 4), punishers_after_cleaning=float((t == M.P).mean()),
                              copiers=float((ru != 0).mean())) for r, (t, ru, _) in zip(cells.pop("resident"), res)]
    rows = {c: [r["rows"] for r in x] for c, x in cells.items()}
    np.savez_compressed(o.out / "series.npz", **{c: np.stack(x).astype(np.float32) for c, x in rows.items()})
    long = judge_long(rows)
    with open(o.out / "runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "seed", "holds", "late_cheaters", "late_P", "late_C", "late_copiers", "max_cheaters_window_late"])
        for c, x in cells.items():
            for r in x:
                z = r["rows"][len(r["rows"]) // 2:]
                w.writerow([c, r["seed"], holds(r["rows"], long["bar"]), *(round(float(v), 4) for v in (cheaters(z).mean(), z[:, 2].mean(),
                            z[:, 0].mean(), z[:, 5].mean(), cheaters(z).max()))])
    (o.out / "long.json").write_text(json.dumps(long, indent=1))
    print(f"long runs done, {time.time() - t0:.0f} s", flush=True)
    jobs = [(c, j, CAP, first_trial) for c, x in enumerate(COMBOS) for j in range(x[3] // kt // JOB)]
    jobs = [jobs[i] for i in np.random.default_rng(1).permutation(len(jobs))]
    done, cpu, stopped = [], 0.0, False
    with Pool(o.workers, init, (res,)) as pool, open(o.out / "trials.jsonl", "w") as f:
        for r in pool.imap_unordered(job_trials, jobs):
            done.append(r)
            f.write(json.dumps(r) + "\n")
            cpu += r["cpu"]
            if cpu > BUDGET_CPU_H * 3600:
                stopped = True
                pool.terminate()
                break
    meta.update(cpu_h_trials=cpu / 3600, wall_s=time.time() - t0, budget_stop=stopped)
    (o.out / "meta.json").write_text(json.dumps(meta, indent=1))
    if stopped:
        sys.exit("budget reached: no verdict")
    t = {name(c): judge([r for r in done if r["c"] == c], c) for c in range(len(COMBOS))}
    (o.out / "trials.json").write_text(json.dumps(t, indent=1))
    v = verdict(long, t)
    by = {k: [r for r in done if name(r["c"]) == k] for k in ("lasts_M_D", "lasts_MN_D")}
    v["D_kept_out_as_cheater_not_only_as_newcomer"] = cheating_matters(by["lasts_M_D"], by["lasts_MN_D"])
    (o.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
