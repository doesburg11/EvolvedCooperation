"""Runner and analysis for the level-3 "arises" test, Part A (ecological_models/level3_arises/README.md).

From the repo root, per stage:
    ./.conda/bin/python -m ecological_models.density_dependent_dispersal.run_lineage_test <stage>

Stages, in this order (each refuses to start without the previous one's summary in data/level3/):
  "burnin"   one burn-in per cell (no helping; b1, b2 evolve under the authors' rule), G_BURN generations, seeds
             BURN_SEEDS; saves the resident state.
  "0"        calibration: two marker groups (no helpers), both arms, both cells, seeds 200-229, 200 generations,
             F = 500; chooses F.
  "1a"       seeds 300-314 of every cell x arm x z_h.
  "interim"  per-cell futility check on the T arm, primary z_h, seeds 300-314 (pooled H_100 and M_100 only).
  "1b"       seeds 315-329, cells that continue only.
  "dilemma"  X arm with helpers common (half of all breeders), 10 runs per cell, seeds 500-509, 100 generations.
  "analyse"  registered criteria; writes stage1_summary.json.
Raw output goes to ~/simulation_results/kg_level3/, outside the repository. Finished runs are validated and skipped on
restart. Any crashed run stops the stage.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

STAGE = "burnin"
WORKERS = 30

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "kg_level3"
DATA = HERE / "data" / "level3"
TOTAL_BREEDERS = 50000
G_BURN = 5000
BURN_SEEDS = {2: 400, 5: 401}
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
DILEMMA_SEEDS = list(range(500, 510))
G_DILEMMA = 100
BOOT = 10_000
ZERO_MARKER_LIMIT = 5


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


def _save(path, meta, **arrays):
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, meta=json.dumps(meta), **arrays)
    os.replace(tmp, path)


def _meta(**kw):
    return dict(code_sha=code_sha(), commit=git_commit(), total_breeders=TOTAL_BREEDERS, **kw)


def burn_path(n):
    return RAW / "burnin" / f"burnin_n{n}.npz"


def resident(n):
    d = np.load(burn_path(n))
    meta = json.loads(str(d["meta"]))
    if meta["code_sha"] != code_sha() or meta["G_burn"] != G_BURN or meta["total_breeders"] != TOTAL_BREEDERS:
        raise RuntimeError(f"burn-in n{n}: other code or settings")
    return d["B"]


def _burn_job(n, c):
    from ecological_models.density_dependent_dispersal import kg_lineage as L
    t0 = time.time()
    B, trace = L.burn_in(n, c, G_BURN, BURN_SEEDS[n], total_breeders=TOTAL_BREEDERS)
    p = burn_path(n)
    p.parent.mkdir(parents=True, exist_ok=True)
    _save(p, _meta(n=n, c=c, G_burn=G_BURN, seed=BURN_SEEDS[n], wall_s=time.time() - t0), B=B, trace=trace)
    return p.name


def _job(stage, n, c, arm, zh, F, seed, path):
    from ecological_models.density_dependent_dispersal import kg_lineage as L
    t0 = time.time()
    out = L.run_lineage(resident(n), n, c, G, seed, ARMS[arm], F, zh, snap=SNAPS)
    snaps = np.stack([out["snaps"][t] for t in (0,) + SNAPS])
    _save(path, _meta(stage=stage, n=n, c=c, arm=arm, z_h=zh, F=F, seed=seed, G=G, wall_s=time.time() - t0),
          H=out["H"], M=out["M"], cost_h=out["cost_h"], total_h=out["total_h"], empty=out["empty"],
          zmean=out["zmean"], snaps=snaps)
    return path.name


def _dilemma_job(n, c, zh, seed, path):
    from ecological_models.density_dependent_dispersal import kg_lineage as L
    share = L.run_common(resident(n), n, c, G_DILEMMA, seed, zh)
    _save(path, _meta(n=n, c=c, z_h=zh, seed=seed, G=G_DILEMMA), share=share)
    return path.name


def load(path):
    d = np.load(path)
    meta = json.loads(str(d["meta"]))
    if meta["code_sha"] != code_sha() or meta["G"] != G or meta["total_breeders"] != TOTAL_BREEDERS:
        raise RuntimeError(f"{path.name}: made with other code or settings")
    if d["H"].shape != (G + 1,) or d["H"][0] != meta["F"] or d["M"][0] != meta["F"]:
        raise RuntimeError(f"{path.name}: founders not as registered at generation 0")
    return d, meta


def run_name(stage, n, c, arm, zh, seed):
    return f"s{stage}_n{n}_c{c}_{arm}_z{zh:.3f}_seed{seed}"


def jobs_for(stage, F=None, cells=None):
    if stage == "0":
        return [("0", n, c, arm, 0.0, STAGE0_F, s) for arm in ("X", "T") for (n, c) in CELLS for s in STAGE0_SEEDS]
    seeds = SEEDS_1A if stage == "1a" else SEEDS_1B
    js = []
    for arm in ("X", "T"):                       # slow arm first
        for (n, c) in (cells or CELLS):
            for zh in (z_primary(n), Z_SECONDARY):
                for s in seeds:
                    js.append(("1", n, c, arm, zh, F, s))
    return js


def _pool(todo, fn):
    """Run jobs with at most WORKERS in flight; a new job is submitted only after one finishes without error, so
    the first failure stops all launching (jobs already running finish) and is re-raised."""
    todo = list(todo)
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(fn, *args) for args in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            names = [f.result() for f in done]              # any failure raises here, before any new submission
            for name in names:
                print("finished", name, flush=True)
                if nxt < len(todo):
                    live.add(ex.submit(fn, *todo[nxt]))
                    nxt += 1


def execute(stage_dir, jobs):
    d = RAW / stage_dir
    d.mkdir(parents=True, exist_ok=True)
    todo = []
    for j in jobs:
        p = d / (run_name(*j[:5], j[6]) + ".npz")
        if p.exists():
            load(p)
        else:
            todo.append((*j, p))
    print(f"{stage_dir}: {len(jobs) - len(todo)} done, {len(todo)} to run on {WORKERS} workers")
    _pool(todo, _job)


def burnin():
    _pool([(n, c) for (n, c) in CELLS if not burn_path(n).exists()], _burn_job)
    out = {}
    for (n, c) in CELLS:
        d = np.load(burn_path(n))
        tr = d["trace"]
        last = tr[1:][-1000:]                         # last 1,000 generations, in two halves
        h1, h2 = last[:len(last) // 2], last[len(last) // 2:]
        out[f"n{n}_c{c}"] = dict(
            seed=BURN_SEEDS[n], G_burn=G_BURN,
            b1_mean_first_half_of_last_1000=float(h1[:, 0].mean()), b1_mean_second_half=float(h2[:, 0].mean()),
            b2_mean_first_half_of_last_1000=float(h1[:, 1].mean()), b2_mean_second_half=float(h2[:, 1].mean()),
            d_last_1000=float(np.nanmean(last[:, 2])), refills=int(np.nansum(tr[1:, 3])),
            final_b1_sd=float(d["B"][:, :, 0].std()), final_b2_sd=float(d["B"][:, :, 1].std()))
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "burnin_summary.json").write_text(json.dumps(dict(cells=out, code_sha=code_sha(), commit=git_commit()),
                                                         indent=1))
    print(json.dumps(out, indent=1))


def ratio_interval(H, M, rng):
    """95% run-bootstrap interval of sum(H) / sum(M); resamples with sum(M) = 0 are dropped and counted.
    Returns (lo, hi, ratios of kept resamples, dropped)."""
    idx = rng.integers(0, len(H), (BOOT, len(H)))
    hs, ms = H[idx].sum(1), M[idx].sum(1)
    keep = ms > 0
    r = hs[keep] / ms[keep]
    if len(r) == 0:
        return None, None, r, int((~keep).sum())
    lo, hi = np.percentile(r, [2.5, 97.5])
    return float(lo), float(hi), r, int((~keep).sum())


def stage0_analyse():
    files = sorted((RAW / "stage0").glob("*.npz"))
    if len(files) != len(jobs_for("0")):
        raise RuntimeError("stage 0 incomplete")
    res = {}
    for (n, c) in CELLS:
        for arm in ARMS:
            rows = []
            for f in files:
                d, meta = load(f)
                if meta["n"] == n and meta["arm"] == arm:
                    rows.append(d["snaps"][1 + SNAPS.index(T_PRIMARY)])
            rows = np.array(rows)                              # runs x 2F per-founder counts at t = 100
            cell = {}
            for Fc in F_CANDIDATES:
                A = rows[:, :Fc].sum(1).astype(float)
                Bm = rows[:, STAGE0_F:STAGE0_F + Fc].sum(1).astype(float)
                rng = np.random.default_rng(0)
                idx = rng.integers(0, len(A), (BOOT, len(A)))
                a, b = A[idx].sum(1), Bm[idx].sum(1)
                ok = (a > 0) & (b > 0)
                lo, hi = np.percentile(np.log(a[ok] / b[ok]), [2.5, 97.5])
                cell[str(Fc)] = dict(log_ratio=float(np.log(A.sum() / Bm.sum())) if A.sum() and Bm.sum() else None,
                                     lo=float(lo), hi=float(hi), half_width=float((hi - lo) / 2),
                                     contains_0=bool(lo <= 0 <= hi), resamples_dropped=int((~ok).sum()),
                                     zero_group_runs=int(((A == 0) | (Bm == 0)).sum()))
            res[f"n{n}_c{c}_{arm}"] = cell
    # contains_0 is reported only (twelve nested 95% intervals; tagging is checked by unit tests)
    F = next((Fc for Fc in F_CANDIDATES if all(res[k][str(Fc)]["half_width"] <= HALF_WIDTH_BAR for k in res)),
             STAGE0_F)
    summary = dict(verdict="OK", F=F, cells=res, code_sha=code_sha(), commit=git_commit())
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
    cells = {}
    for (n, c) in CELLS:
        runs = tab[(n, c, "T", z_primary(n))]
        H = sum(float(d["H"][T_PRIMARY]) for _, d in runs)
        M = sum(float(d["M"][T_PRIMARY]) for _, d in runs)
        r = H / M if M > 0 else float("inf")
        cells[f"n{n}_c{c}"] = dict(R_T_primary_first_15=r, decision="STOP (futility)" if r <= 1.0 else "CONTINUE")
    out = dict(cells=cells, continue_cells=[[n, c] for (n, c) in CELLS if cells[f"n{n}_c{c}"]["decision"] == "CONTINUE"])
    (DATA / "interim.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def dilemma():
    d = RAW / "dilemma"
    d.mkdir(parents=True, exist_ok=True)
    todo = [(n, c, z_primary(n), s, d / f"n{n}_seed{s}.npz") for (n, c) in CELLS for s in DILEMMA_SEEDS
            if not (d / f"n{n}_seed{s}.npz").exists()]
    _pool(todo, _dilemma_job)
    out = {}
    rng = np.random.default_rng(0)
    for (n, c) in CELLS:
        sh = np.array([np.load(d / f"n{n}_seed{s}.npz")["share"][G_DILEMMA] for s in DILEMMA_SEEDS])
        boots = sh[rng.integers(0, len(sh), (BOOT, len(sh)))].mean(1)
        hi = float(np.percentile(boots, 97.5))
        out[f"n{n}_c{c}"] = dict(z_h=z_primary(n), mean_share_t100=float(sh.mean()), upper_95=hi,
                                 within_group_disadvantage=bool(hi < 0.5),
                                 group_benefit=bool(0.5 + 0.5 * (1 - z_primary(n)) * z_primary(n) > 0.5))
    (DATA / "dilemma_summary.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def analyse():
    F = json.loads((DATA / "stage0_summary.json").read_text())["F"]
    cont = [tuple(x) for x in json.loads((DATA / "interim.json").read_text())["continue_cells"]]
    dil = json.loads((DATA / "dilemma_summary.json").read_text())
    rng = np.random.default_rng(0)
    cells = {}
    for (n, c) in CELLS:
        seeds = SEEDS_1A + SEEDS_1B if (n, c) in cont else SEEDS_1A
        tab = stage1_table(seeds)
        for zh in (z_primary(n), Z_SECONDARY):
            key = f"n{n}_c{c}_z{zh:.3f}"
            if (n, c) not in cont:
                cells[key] = dict(primary=(zh != Z_SECONDARY), stopped_at_interim=True, passes=False,
                                  inconclusive=False)
                continue
            res = {}
            for arm in ("T", "X"):
                runs = tab[(n, c, arm, zh)]
                if len(runs) != len(seeds):
                    raise RuntimeError(f"{key} {arm}: {len(runs)} runs, {len(seeds)} expected")
                H = np.array([d["H"][T_PRIMARY] for _, d in runs])
                M = np.array([d["M"][T_PRIMARY] for _, d in runs])
                lo, hi, boots, dropped = ratio_interval(H, M, rng)
                res[arm] = dict(R=float(H.sum() / M.sum()) if M.sum() > 0 else None, lo=lo, hi=hi,
                                resamples_dropped=dropped, zero_marker_runs=int((M == 0).sum()), boots=boots,
                                R_other_t={str(t): float(sum(d["H"][t] for _, d in runs) /
                                                         max(1.0, sum(d["M"][t] for _, d in runs))) for t in SNAPS},
                                refills=int(sum(np.nansum(d["empty"]) for _, d in runs)))
            bt, bx = res["T"].pop("boots"), res["X"].pop("boots")
            # registered: more than ZERO_MARKER_LIMIT runs without markers in either arm -> inconclusive, whatever the
            # ratio; decided before any ratio is used, so an undefined ratio cannot stop the analysis
            # (len 0 means every resample of that arm had no markers: R undefined, so also marker loss)
            inconclusive = (max(res["T"]["zero_marker_runs"], res["X"]["zero_marker_runs"]) > ZERO_MARKER_LIMIT
                            or len(bt) == 0 or len(bx) == 0)
            if inconclusive:
                r_lo, a, b, cc = None, False, False, False
            else:
                m = min(len(bt), len(bx))
                with np.errstate(divide="ignore", invalid="ignore"):
                    q = bt[:m] / bx[:m]                       # R_X = 0 with R_T > 0 gives inf (T above X)
                q = q[~np.isnan(q)]                           # 0 / 0: no helpers in either arm's resample
                q = np.minimum(q, np.finfo(float).max)        # percentile interpolation is undefined at inf
                r_lo = float(np.percentile(q, 2.5)) if len(q) else None
                a, b, cc = res["T"]["lo"] > 1.0, res["X"]["lo"] <= 1.0, r_lo is not None and r_lo > 1.0
            cells[key] = dict(primary=(zh != Z_SECONDARY), stopped_at_interim=False, T=res["T"], X=res["X"],
                              ratio_T_over_X_lo=r_lo, a=bool(a), b=bool(b), c=bool(cc),
                              passes=bool(a and b and cc and not inconclusive), inconclusive=bool(inconclusive))
    prim = [v for v in cells.values() if v["primary"]]
    if any(v["inconclusive"] for v in prim):
        verdict = "inconclusive"
    else:
        npass = sum(v["passes"] for v in prim)
        verdict = {2: "arises: passed", 1: "arises: passed at one setting", 0: "arises: failed"}[npass]
    dilemma_yes = {k: bool(v["within_group_disadvantage"] and v["group_benefit"]) for k, v in dil.items()}
    summary = dict(verdict=verdict, F=F, cells=cells, dilemma_yes=dilemma_yes, code_sha=code_sha(),
                   commit=git_commit())
    (DATA / "stage1_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


def main(stage=None):
    global STAGE
    if stage is not None:
        STAGE = stage
    if STAGE == "burnin":
        burnin()
        return
    for n, _ in CELLS:
        resident(n)                                     # burn-in present and made with this code
    if STAGE == "0":
        execute("stage0", jobs_for("0"))
        stage0_analyse()
        return
    F = json.loads((DATA / "stage0_summary.json").read_text())["F"]
    if STAGE == "1a":
        execute("stage1", jobs_for("1a", F))
    elif STAGE == "interim":
        interim()
    elif STAGE == "1b":
        cont = [tuple(x) for x in json.loads((DATA / "interim.json").read_text())["continue_cells"]]
        if not cont:
            raise RuntimeError("interim check stopped every cell")
        execute("stage1", jobs_for("1b", F, cont))
    elif STAGE == "dilemma":
        dilemma()
    elif STAGE == "analyse":
        analyse()
    else:
        raise ValueError(STAGE)


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else None)
