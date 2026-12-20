"""Runner and analysis for the level-3 "arises" test, Part A (ecological_models/level3_arises/README.md).

Edit STAGE below, then run from the repo root:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lineage_test

Stages (in this order; each refuses to start unless the previous one has a summary in data/level3/):
  "0"        calibration: two marker groups (no helpers), T arm, both cells, seeds 200-229, 200 generations, F = 500;
             writes stage0_summary.json with the chosen F (rule in the README).
  "1a"       first half of the test: seeds 300-314 of every cell x arm x z_h, F from stage 0.
  "interim"  registered interim check (reads only pooled H_100 and M_100 of the primary z_h, T arm, seeds 300-314);
             writes interim.json with STOP or CONTINUE.
  "1b"       second half: seeds 315-329, only if interim.json says CONTINUE.
  "analyse"  registered analysis of all 30 seeds; writes stage1_summary.json.

Raw output (one .npz per run) goes to ~/simulation_results/kg_level3/, outside the repository. Finished runs are
validated and skipped on restart. Any crashed run stops the stage.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

STAGE = "0"
WORKERS = 30

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "kg_level3"
DATA = HERE / "data" / "level3"
G = 200
T_PRIMARY = 100
SNAPS = (25, 50, 100, 200)
CELLS = [(2, 0.8), (5, 0.8)]
ARMS = {"T": False, "X": True}                   # value: shuffle
STAGE0_SEEDS = list(range(200, 230))
STAGE0_F = 500
F_CANDIDATES = (100, 250, 500)
HALF_WIDTH_BAR = 0.20
SEEDS_1A = list(range(300, 315))
SEEDS_1B = list(range(315, 330))
Z_SECONDARY = 0.1
BOOT = 10_000
ZERO_MARKER_LIMIT = 5
TOTAL_BREEDERS = 50000


def z_primary(n):
    """The cell's Stage M T-arm endpoint mean z (equal-weight mean of the ten runs' zbar), three decimals."""
    s = json.loads((HERE / "data" / "stage_m_summary.json").read_text())
    runs = s["cells"][f"n{n}_c0.8"]["T"]["runs"]
    return round(float(np.mean([r["zbar"] for r in runs])), 3)


def code_sha():
    h = hashlib.sha256()
    for name in ("kg_lineage.py", "kg_model.py"):
        h.update((HERE / name).read_bytes())
    return h.hexdigest()[:16]


def git_commit():
    root = HERE.parents[1]
    return subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def run_name(stage, n, c, arm, zh, seed):
    return f"s{stage}_n{n}_c{c}_{arm}_z{zh:.3f}_seed{seed}"


def _job(stage, n, c, arm, zh, F, seed, path):
    from ecological_models.density_dependent_dispersal import kg_lineage as L
    t0 = time.time()
    out = L.run_lineage(n, c, G, seed, ARMS[arm], F, zh, snap=SNAPS, total_breeders=TOTAL_BREEDERS)
    snaps = np.stack([out["snaps"][t] for t in (0,) + SNAPS])
    meta = dict(stage=stage, n=n, c=c, arm=arm, z_h=zh, F=F, seed=seed, G=G, total_breeders=TOTAL_BREEDERS, code_sha=code_sha(), commit=git_commit(),
                wall_s=time.time() - t0)
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, H=out["H"], M=out["M"], cost_h=out["cost_h"], total_h=out["total_h"],
                        empty=out["empty"], zmean=out["zmean"], snaps=snaps, meta=json.dumps(meta))
    os.replace(tmp, path)
    return path.name


def load(path):
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    if meta["code_sha"] != code_sha() or meta["G"] != G or meta["total_breeders"] != TOTAL_BREEDERS:
        raise RuntimeError(f"{path.name}: made with other code or length")
    if d["H"].shape != (G + 1,) or d["H"][0] != meta["F"] or d["M"][0] != meta["F"]:
        raise RuntimeError(f"{path.name}: founders not as registered at generation 0")
    return d, meta


def jobs_for(stage, F=None):
    if stage == "0":
        return [("0", n, c, "T", 0.0, STAGE0_F, s) for (n, c) in CELLS for s in STAGE0_SEEDS]
    seeds = SEEDS_1A if stage == "1a" else SEEDS_1B
    js = []
    for arm in ("X", "T"):                       # slow arm first
        for (n, c) in CELLS:
            for zh in (z_primary(n), Z_SECONDARY):
                for s in seeds:
                    js.append(("1", n, c, arm, zh, F, s))
    return js


def execute(stage, jobs):
    d = RAW / f"stage{stage}"
    d.mkdir(parents=True, exist_ok=True)
    todo = []
    for j in jobs:
        p = d / (run_name(*j[:5], j[6]) + ".npz")
        if p.exists():
            load(p)
        else:
            todo.append((j, p))
    print(f"stage {stage}: {len(jobs) - len(todo)} done, {len(todo)} to run on {WORKERS} workers")
    with ProcessPoolExecutor(WORKERS) as ex:
        futs = {ex.submit(_job, *j, p): p for j, p in todo}
        for f in as_completed(futs):
            print("finished", f.result(), flush=True)      # raises (stops the stage) if the run crashed


def boot_lower_upper(H, M, rng):
    """95% run-bootstrap interval of sum(H) / sum(M)."""
    idx = rng.integers(0, len(H), (BOOT, len(H)))
    hs, ms = H[idx].sum(1), M[idx].sum(1)
    r = np.where(ms > 0, hs / np.maximum(ms, 1), np.inf)
    return np.percentile(r, [2.5, 97.5]), r


def stage0_analyse():
    files = sorted((RAW / "stage0").glob("*.npz"))
    if len(files) != len(jobs_for("0")):
        raise RuntimeError("stage 0 incomplete")
    res = {}
    for (n, c) in CELLS:
        rows = []
        for f in files:
            d, meta = load(f)
            if meta["n"] == n:
                rows.append(d["snaps"][1 + SNAPS.index(T_PRIMARY)])
        rows = np.array(rows)                                  # runs x 2F per-founder counts at t = 100
        cell = {}
        for Fc in F_CANDIDATES:
            A = rows[:, :Fc].sum(1).astype(float)
            Bm = rows[:, STAGE0_F:STAGE0_F + Fc].sum(1).astype(float)
            rng = np.random.default_rng(0)
            idx = rng.integers(0, len(A), (BOOT, len(A)))
            a, b = A[idx].sum(1), Bm[idx].sum(1)
            ok = (a > 0) & (b > 0)
            lr = np.log(a[ok] / b[ok])
            lo, hi = np.percentile(lr, [2.5, 97.5])
            cell[str(Fc)] = dict(log_ratio=float(np.log(A.sum() / Bm.sum())), lo=float(lo), hi=float(hi),
                                 half_width=float((hi - lo) / 2), contains_0=bool(lo <= 0 <= hi),
                                 resamples_dropped=int((~ok).sum()))
        res[f"n{n}_c{c}"] = cell
    # whether each interval contains 0 is reported only (six nested 95% intervals; tagging is checked by unit tests)
    F = next((Fc for Fc in F_CANDIDATES if all(res[k][str(Fc)]["half_width"] <= HALF_WIDTH_BAR for k in res)),
             STAGE0_F)
    verdict = "OK"
    summary = dict(verdict=verdict, F=F, cells=res, code_sha=code_sha(), commit=git_commit())
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "stage0_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def stage1_table(seeds):
    tab = {}
    for f in sorted((RAW / "stage1").glob("*.npz")):
        d, meta = load(f)
        if meta["seed"] not in seeds:
            continue
        key = (meta["n"], meta["c"], meta["arm"], round(meta["z_h"], 3))
        tab.setdefault(key, []).append((meta["seed"], d))
    return tab


def interim():
    F = json.loads((DATA / "stage0_summary.json").read_text())["F"]
    tab = stage1_table(SEEDS_1A)
    if sum(len(v) for v in tab.values()) != len(jobs_for("1a", F)):
        raise RuntimeError("stage 1a incomplete")
    pooled = {}
    for (n, c) in CELLS:
        runs = tab[(n, c, "T", z_primary(n))]
        H = sum(float(d["H"][T_PRIMARY]) for _, d in runs)
        M = sum(float(d["M"][T_PRIMARY]) for _, d in runs)
        pooled[f"n{n}_c{c}"] = H / M if M > 0 else float("inf")
    stop = all(r <= 1.0 for r in pooled.values())
    out = dict(decision="STOP (futility)" if stop else "CONTINUE", R_T_primary_first_15=pooled)
    (DATA / "interim.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def analyse():
    F = json.loads((DATA / "stage0_summary.json").read_text())["F"]
    tab = stage1_table(SEEDS_1A + SEEDS_1B)
    rng = np.random.default_rng(0)
    cells = {}
    for (n, c) in CELLS:
        for zh in (z_primary(n), Z_SECONDARY):
            res = {}
            for arm in ("T", "X"):
                runs = tab[(n, c, arm, zh)]
                if len(runs) != len(SEEDS_1A) + len(SEEDS_1B):
                    raise RuntimeError(f"n{n} {arm} z{zh}: {len(runs)} runs, {len(SEEDS_1A) + len(SEEDS_1B)} expected")
                H = np.array([d["H"][T_PRIMARY] for _, d in runs])
                M = np.array([d["M"][T_PRIMARY] for _, d in runs])
                (lo, hi), boots = boot_lower_upper(H, M, rng)
                res[arm] = dict(R=float(H.sum() / M.sum()) if M.sum() > 0 else None, lo=float(lo), hi=float(hi),
                                zero_marker_runs=int((M == 0).sum()), boots=boots,
                                R_other_t={str(t): float(sum(d["H"][t] for _, d in runs) /
                                                         max(1.0, sum(d["M"][t] for _, d in runs))) for t in SNAPS},
                                refills=int(sum(np.nansum(d["empty"]) for _, d in runs)),
                                cost_share_1_100=float(sum(np.nansum(d["cost_h"][1:T_PRIMARY + 1]) for _, d in runs) /
                                                       sum(np.nansum(d["total_h"][1:T_PRIMARY + 1]) for _, d in runs))
                                if zh > 0 else None)
            ratio = res["T"].pop("boots") / res["X"].pop("boots")
            r_lo = float(np.percentile(ratio, 2.5))
            a = res["T"]["lo"] > 1.0
            b = res["X"]["lo"] <= 1.0
            cc = r_lo > 1.0
            inconclusive = res["T"]["zero_marker_runs"] > ZERO_MARKER_LIMIT or res["X"]["zero_marker_runs"] > ZERO_MARKER_LIMIT
            dilemma = (res["T"]["cost_share_1_100"] is not None and res["T"]["cost_share_1_100"] >= 0.95
                       and res["X"]["R"] is not None and res["X"]["R"] <= 1.0)
            cells[f"n{n}_c{c}_z{zh:.3f}"] = dict(primary=(zh != Z_SECONDARY), T=res["T"], X=res["X"],
                                                 ratio_T_over_X_lo=r_lo, a=a, b=b, c=cc,
                                                 passes=(a and b and cc and not inconclusive),
                                                 inconclusive=inconclusive, dilemma_yes=dilemma)
    prim = [v for v in cells.values() if v["primary"]]
    if any(v["inconclusive"] for v in prim):
        verdict = "inconclusive"
    else:
        npass = sum(v["passes"] for v in prim)
        verdict = {2: "arises: passed", 1: "arises: passed at one setting", 0: "arises: failed"}[npass]
    summary = dict(verdict=verdict, F=F, cells=cells, code_sha=code_sha(), commit=git_commit())
    (DATA / "stage1_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def main():
    if STAGE == "0":
        execute("0", jobs_for("0"))
        stage0_analyse()
        return
    s0 = json.loads((DATA / "stage0_summary.json").read_text())
    if s0["verdict"] != "OK":
        raise RuntimeError("stage 0 did not pass")
    F = s0["F"]
    if STAGE == "1a":
        execute("1", jobs_for("1a", F))
    elif STAGE == "interim":
        interim()
    elif STAGE == "1b":
        if json.loads((DATA / "interim.json").read_text())["decision"] != "CONTINUE":
            raise RuntimeError("interim check said STOP")
        execute("1", jobs_for("1b", F))
    elif STAGE == "analyse":
        analyse()
    else:
        raise ValueError(STAGE)


if __name__ == "__main__":
    main()
