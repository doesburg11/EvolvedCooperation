"""Registered run of PREREG.md: part A (runs with mutation), part B (rare invaders), verdict.

    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformist_punishment.run --out ecological_models/conformist_punishment/data/main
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
from scipy.stats import binomtest

from ecological_models.conformist_punishment import model as M

SEEDS, RESIDENTS, JOB, CAP = 60, 20, 100, 200_000
MARKS = (10, 50, 200)
T_MARK = 1  # index of the registered mark, 50 periods
BUDGET_CPU_H = 40.0
# part A: name -> (arm, start, settings)
CELLS = {
    "M": ("M", "common", {}), "R": ("R", "common", {}), "P": ("P", "common", {}), "MX": ("MX", "common", {}),
    "RX": ("RX", "common", {}), "N": ("N", "common", {}), "MZ": ("MZ", "common", {}), "MN": ("MN", "common", {}),
    "M_allD": ("M", "allD", {}), "R_allD": ("R", "allD", {}), "P_allD": ("P", "allD", {}),
    "M_f01": ("M", "common", dict(f=0.1)), "R_f01": ("R", "common", dict(f=0.1)),
    "M_f05": ("M", "common", dict(f=0.5)), "R_f05": ("R", "common", dict(f=0.5)),
    "M3": ("M3", "common", {}),
    "M_n8": ("M", "common", dict(n=8)), "R_n8": ("R", "common", dict(n=8)), "P_n8": ("P", "common", dict(n=8)),
    "M_n64": ("M", "common", dict(n=64)), "R_n64": ("R", "common", dict(n=64)), "P_n64": ("P", "common", dict(n=64)),
    "ME": ("ME", "common", {}), "RE": ("RE", "common", {}),
}
# part B: (arm, invader, trials)
INV = {"D": M.D, "H": M.H, "C": M.C}
COMBOS = [("M", "D", 200_000), ("M", "H", 200_000), ("M", "C", 200_000), ("RX", "D", 100_000), ("RX", "H", 100_000),
          ("R", "D", 100_000), ("R", "H", 100_000), ("P", "D", 100_000), ("P", "H", 100_000), ("MX", "D", 100_000),
          ("MX", "H", 100_000), ("MN", "D", 100_000)]
KEYS = [f"{k}{s}" for s in ("", "_end") for k in ("fC", "fD", "fP", "grass", "special")]


def job_a(task):
    cell, arm, kind, kw, seed = task
    t0 = time.process_time()
    r = M.run_mutation(M.arm(arm, **kw), kind, seed)
    r.update(cell=cell, seed=seed, cpu=time.process_time() - t0)
    if cell != "resident":
        del r["state"]
    return r


RES = None


def init_b(res):
    global RES
    RES = res


def job_b(task):
    c, arm, inv, j, kw, cap = task
    t0 = time.process_time()
    prm, rows = M.arm(arm, **kw), []
    for i in range(j * JOB, (j + 1) * JOB):
        lab, t, sizes = M.trial(prm, RES[j % len(RES)], INV[inv], 20_000_000 + 1_000_000 * c + i, cap, MARKS)
        rows.append((lab, t, sizes))
    return dict(c=c, j=j, counts={k: sum(r[0] == k for r in rows) for k in ("I", "M", "lost", "censored")},
                sizes=np.sum([r[2] for r in rows], 0).tolist(), periods=int(sum(r[1] for r in rows)),
                cpu=time.process_time() - t0)


def keeps(r, ref):
    return bool(max(r["fD"], r["fD_end"]) <= ref - 0.1 and min(r["fP"], r["fP_end"]) >= 0.25)


def judge_a(rows: dict) -> dict:
    ref = float(np.mean([r["fD"] for r in rows["N"]]))
    need, most = 0.75 * len(rows["M"]), 0.25 * len(rows["RX"])
    k = {c: sum(keeps(r, ref) for r in x) for c, x in rows.items()}
    m, r = (np.array([x["fD"] for x in rows[c]]) for c in "MR")
    g = np.random.default_rng(0)
    b = g.choice(m, (10_000, m.size)).mean(1) - g.choice(r, (10_000, r.size)).mean(1)
    lo, hi = np.percentile(b, [2.5, 97.5])
    ok = 0.30 <= ref <= 0.37
    return dict(D_ref=ref, reference_valid=ok, keeps=k, A1=bool(k["M"] >= need), A2=bool(k["RX"] <= most),
                held="INVALID" if not ok else "PASSED" if k["M"] >= need and k["RX"] <= most else "FAILED",
                M_minus_R=dict(mean=float(m.mean() - r.mean()), ci95=[float(lo), float(hi)]), copying_adds=bool(hi <= -0.05),
                means={c: {q: round(float(np.mean([y[q] for y in x])), 4) for q in KEYS} for c, x in rows.items()})


def resample(jobs: list[dict], seed: int, pick_seed: int | None = None) -> np.ndarray:
    """10,000 resamples of summed lineage sizes: first the resident populations, then the jobs of each (job j uses resident j mod 20).
    Two arms given the same pick_seed get the same resident populations in every resample."""
    jobs = sorted(jobs, key=lambda r: r["j"])  # the order in which jobs finished must not matter
    g = np.random.default_rng(seed)
    by = [np.array([j["sizes"] for j in jobs if j["j"] % RESIDENTS == x], float) for x in range(RESIDENTS)]
    by = [x for x in by if len(x)]
    out = np.zeros((10_000, *by[0].shape[1:]))
    pick = (g if pick_seed is None else np.random.default_rng(pick_seed)).integers(0, len(by), (10_000, len(by)))
    for x, s in enumerate(by):
        for b, c in zip(*np.unique(np.nonzero(pick == x)[0], return_counts=True)):
            out[b] += np.tensordot(g.multinomial(c * len(s), np.full(len(s), 1 / len(s))), s, 1)
    return out


def ratio(a, b):
    with np.errstate(divide="ignore", invalid="ignore"):
        x = a / b
    return np.where(np.isnan(x), np.inf, x)  # 0/0 cannot support "grows less"


def judge_combo(jobs: list[dict], seed: int) -> dict:
    n = {k: sum(j["counts"][k] for j in jobs) for k in ("I", "M", "lost", "censored")}
    s = np.array([j["sizes"] for j in jobs], float)  # jobs x marks x (invader, marker)
    bs = resample(jobs, seed)
    out = {}
    for a, t in enumerate(MARKS):
        num, den = s[:, a].sum(0)
        lo, hi = np.percentile(ratio(bs[:, a, 0], bs[:, a, 1]), [2.5, 97.5], method="nearest")
        out[t] = dict(R=float(num / den) if den else None, ci95=[float(lo), float(hi)])
    tot = n["I"] + n["M"]
    less = binomtest(n["I"] + n["censored"], tot + n["censored"], 0.5, alternative="less").pvalue if tot + n["censored"] else 1.0
    more = binomtest(n["I"], tot + n["censored"], 0.5, alternative="greater").pvalue if tot + n["censored"] else 1.0
    lo, hi = out[MARKS[T_MARK]]["ci95"]
    trials = sum(n.values())
    return dict(trials=trials, fixed=n, growth=out, p_less=float(less), p_more=float(more), spoiled=bool(n["censored"] > 0.01 * trials),
                kept_out=bool(hi < 1 and less < 0.05), takes_over=bool(lo > 1 and more < 0.05), enough=bool(n["M"] >= 10))


def part(c: dict, key: str) -> str:
    """A shown takeover does not need marker fixations; 'kept out' needs at least 10 of them."""
    if c["spoiled"]:
        return "INCONCLUSIVE"
    if c[key]:
        return "PASSED" if key == "takes_over" or c["enough"] else "INCONCLUSIVE"
    return "FAILED" if c["enough"] else "INCONCLUSIVE"


def cheating_matters(jobs_m: list[dict], jobs_mn: list[dict]) -> dict:
    """Growth of D in M over growth of the same newcomer without any payoff difference (MN), after 10 periods."""
    x, y = (ratio(s[:, 0, 0], s[:, 0, 1]) for s in (resample(jobs_m, 101, 100), resample(jobs_mn, 102, 100)))
    lo, hi = np.percentile(ratio(x, y), [2.5, 97.5], method="nearest")
    return dict(ci95=[float(lo), float(hi)], yes=bool(hi < 1))


def credited(a: dict, b: dict, lasts: str) -> bool | None:
    """The label is credited to majority copying only if random copying in the same places is shown to fail. None: undecided."""
    if lasts != "PASSED" or not a["copying_adds"]:
        return False
    parts = [part(b[f"R_{i}"], "kept_out") for i in "DH"]
    if a["keeps"]["R"] < 0.75 * SEEDS or "FAILED" in parts:
        return True
    return None if "INCONCLUSIVE" in parts else False


def verdict(a: dict, b: dict) -> dict:
    parts = {f"{arm}_{i}": part(b[f"{arm}_{i}"], key) for arm, key in (("M", "kept_out"), ("RX", "takes_over")) for i in "DH"}
    v = set(parts.values())
    inv = "FAILED" if "FAILED" in v else "INCONCLUSIVE" if "INCONCLUSIVE" in v else "PASSED"
    both = {a["held"], inv}
    lasts = "FAILED" if "FAILED" in both else "PASSED" if both == {"PASSED"} else "INCONCLUSIVE"
    return dict(part_A_held=a["held"], part_B=parts, part_B_invaders=inv, lasts=lasts,
                label="level 2, dilemma (arises: assumed, not tested)" if lasts == "PASSED" else "no level from this test",
                majority_copying_lowers_cheating_under_mutation=a["copying_adds"] if a["reference_valid"] else None,
                label_credited_to_majority_copying=credited(a, b, lasts),
                C_kept_out_partial_test=part(b["M_C"], "kept_out"))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=28)
    ap.add_argument("--rehearse", action="store_true", help="tiny world, few runs, other seeds: checks the code only")
    o = ap.parse_args(argv)
    if o.out.exists():
        sys.exit(f"{o.out} exists; refusing to overwrite")
    tiny = dict(N=8) if o.rehearse else {}
    seeds, combos, cap, base = (4, [(a, i, 4000) for a, i, _ in COMBOS], 3000, 8_000_000) if o.rehearse else (SEEDS, COMBOS, CAP, 1_000_000)
    git = lambda *x: subprocess.run(["git", *x], capture_output=True, text=True).stdout.strip()  # noqa: E731
    dirty = git("status", "--porcelain", "--", str(Path(__file__).parent))
    if dirty and not o.rehearse:
        sys.exit("uncommitted changes in the module; commit first\n" + dirty)
    o.out.mkdir(parents=True)
    t0 = time.time()
    meta = dict(commit=git("rev-parse", "HEAD"), rehearsal=o.rehearse, python=platform.python_version(), numpy=np.__version__,
                numba=numba.__version__, started=time.strftime("%Y-%m-%d %H:%M:%S %Z"))
    tasks = [(c, arm, kind, {**kw, **tiny}, base + 1000 * i + s) for i, (c, (arm, kind, kw)) in enumerate(CELLS.items()) for s in range(seeds)]
    tasks += [("resident", "M", "common", tiny, base + 900_000 + s) for s in range(RESIDENTS)]
    M.run_mutation(M.arm("M", N=2, n=4), "common", 0, 2)  # compile once, before the workers start
    rows: dict = {}
    with Pool(o.workers) as pool:
        for r in pool.imap_unordered(job_a, tasks, chunksize=2):
            rows.setdefault(r["cell"], []).append(r)
    for x in rows.values():
        x.sort(key=lambda r: r["seed"])
    res = [(M.clean(r["state"][0], np.random.default_rng(r["seed"])), r["state"][2]) for r in rows["resident"]]
    meta["cpu_h_A"] = sum(r["cpu"] for x in rows.values() for r in x) / 3600
    meta["residents"] = [dict(seed=r["seed"], fD_end=r["fD_end"], fP_end=r["fP_end"], P_share_after_cleaning=float((t == M.P).mean()))
                         for r, (t, _) in zip(rows.pop("resident"), res)]
    with open(o.out / "runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cell", "seed", *KEYS])
        w.writerows([c, r["seed"], *(round(r[k], 5) for k in KEYS)] for c, x in rows.items() for r in x)
    np.savez_compressed(o.out / "series.npz", **{c: np.stack([r["rows"] for r in x]) for c, x in rows.items()})
    a = judge_a(rows)
    (o.out / "part_a.json").write_text(json.dumps(a, indent=1))
    print(f"part A done, {time.time() - t0:.0f} s", flush=True)
    jobs = [(c, arm, inv, j, tiny, cap) for c, (arm, inv, k) in enumerate(combos) for j in range(k // JOB)]
    jobs = [jobs[i] for i in np.random.default_rng(1).permutation(len(jobs))]
    done, cpu, stopped = [], 0.0, False
    with Pool(o.workers, init_b, (res,)) as pool, open(o.out / "trials.jsonl", "w") as f:
        for r in pool.imap_unordered(job_b, jobs):
            done.append(r)
            f.write(json.dumps(r) + "\n")
            cpu += r["cpu"]
            if cpu > BUDGET_CPU_H * 3600:
                stopped = True
                pool.terminate()
                break
    meta.update(cpu_h_B=cpu / 3600, wall_s=time.time() - t0, budget_stop=stopped)
    (o.out / "meta.json").write_text(json.dumps(meta, indent=1))
    if stopped:
        sys.exit("budget reached: part B INCONCLUSIVE, no verdict")
    b = {f"{arm}_{inv}": judge_combo(sorted((r for r in done if r["c"] == c), key=lambda r: r["j"]), c)
         for c, (arm, inv, _) in enumerate(combos)}
    (o.out / "part_b.json").write_text(json.dumps(b, indent=1))
    v = verdict(a, b)
    at = {f"{arm}_{inv}": [r for r in done if r["c"] == c] for c, (arm, inv, _) in enumerate(combos)}
    v["kept_out_as_a_cheater_not_only_as_a_newcomer"] = cheating_matters(at["M_D"], at["MN_D"])
    (o.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print(json.dumps(v, indent=1))


if __name__ == "__main__":
    main()
