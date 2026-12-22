"""Runner and analysis of the indirect-reciprocity level-1 test (ecological_models/level1_ir/README.md).

From the repo root, per stage (each refuses to start without the previous stage's summary):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1.run_level1 <stage>

Stages, in order:
  0         Part A neutral calibration per arm (both tagged groups defectors), jobs of JOB trials, until S0_FIX
            fixations or S0_MAX trials; gives rho_M, K per arm and the block-position check.
  a1        Part A, first half of each arm's jobs (registered random launch order).
  interim   futility (T) and budget check on the a1 jobs.
  a2        Part A, second half (arms not stopped).
  B         Part B, dilemma (shuffled arm).
  C         Part C, the runs with invaders arising.
  analyse   registered criteria and the label.
Raw output: ~/simulation_results/ir_level1/; summaries in data/.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np
from scipy.stats import beta as beta_dist
from scipy.stats import binomtest, fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V

HERE = Path(__file__).resolve().parent
LASTS_ANALYSIS = HERE.parent / "level2_lasts" / "data" / "analysis.json"
RAW = Path.home() / "simulation_results" / "ir_level1"
DATA = HERE / "data"
WORKERS = 30

JOB = 100                                   # Part A trials per job (one output file)
S0_FIX, S0_MAX = 40, 30_000
S0_SEED = {"T": 9_000_000, "X": 9_500_000}
A_SEED = {"T": 10_000_000, "X": 10_500_000}
TARGET_MARKER_FIX = 40
K_MAX = 40_000
T_PRIMARY = 200
BUDGET_CPU_H = 100.0
BOOT, ALPHA = 10_000, 0.05
CAL_P = 0.05
B_MIX_SEEDS = tuple(range(950, 970))        # 20 mixed runs
B_PURE_SEEDS = tuple(range(970, 980))       # 10 runs each of all-DISC and all-ALLD (same seeds)
C_SEEDS = tuple(range(1000, 1200))          # 200 runs per arm; T and X share seeds
FLOOR = 0.5                                 # mean g floor (Part C)
RISE_BY = 5000                              # a run has risen if w(s) >= FLOOR for some s <= RISE_BY
HOLD_FROM = 5000
L1_MIN_RISEN, L1_SHARE = 10, 0.9
L2_SHARE, L2_LAST = 0.9, 5000
L3_P = 0.01
LASTS_SHA = "2ba6eed774b4d1a9"              # the lasts test's experiment hash (rho_D for criterion b2)


def code_sha():
    """Identity of the frozen experiment: the model, the lasts settings, the rung-17b runner whose constants the model
    is called with, this test's trial code and this whole runner (every stage, measure and verdict rule)."""
    lad = HERE.parent
    files = (lad / "level2_lasts" / "model.py", lad / "level2_lasts" / "lasts.py",
             lad / "rung17b_imitation" / "run.py", HERE / "level1.py", HERE / "run_level1.py")
    src = b"".join(f.read_bytes() for f in files)
    return hashlib.sha256(src).hexdigest()[:16]


def git_commit():
    return subprocess.run(["git", "-C", str(HERE.parents[4]), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def _save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, path)


def _load(name):
    d = json.loads((DATA / name).read_text())
    if d["code_sha"] != code_sha():
        raise RuntimeError(f"{name} from other code or settings")
    return d


# ------------------------------------------------------------------ Part A trials

def _a_job(tag, arm, calib, first_seed, path):
    if path.exists():
        if json.loads(path.read_text())["code_sha"] != code_sha():
            raise RuntimeError(f"{path.name}: existing output from other code or settings")
        return path.name
    rows = []
    t0 = time.process_time()
    for j in range(JOB):
        seed = first_seed + j
        r = V.run_arises(arm, seed, calib=calib)
        validate_trial(r)
        r.update(seed=seed)
        rows.append(r)
    _save_json(path, dict(tag=tag, arm=arm, calib=calib, rows=rows, code_sha=code_sha(), commit=git_commit(),
                          cpu_s=time.process_time() - t0))
    return path.name


def validate_trial(r):
    if r["outcome"] not in ("inv_fix", "mark_fix", "both_lost", "extinct", "censored"):
        raise ValueError("outcome")
    if not (0 < r["t_end"] <= V.G_MAX):
        raise ValueError("t_end")
    if set(r["sizes"]) != {str(t) for t in V.T_GROWTH}:
        raise ValueError("sizes")
    for t, (d, m, n) in r["sizes"].items():
        if d < 0 or m < 0 or d + m > n:
            raise ValueError("sizes")
    if r["outcome"] == "censored" and r["t_end"] != V.G_MAX:
        raise ValueError("censored before G_MAX")


def _pool(fn, todo):
    todo = list(todo)
    if not todo:
        return
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(fn, *a) for a in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for f in done:
                print("finished", f.result(), flush=True)      # a failure raises here: no new submissions
                if nxt < len(todo):
                    live.add(ex.submit(fn, *todo[nxt]))
                    nxt += 1


def read_jobs(tag, arm, ks):
    rows, cpu = [], 0.0
    for k in ks:
        d = json.loads((RAW / tag / f"{arm}_{k:04d}.json").read_text())
        if d["code_sha"] != code_sha():
            raise RuntimeError("other code")
        rows.extend(d["rows"])
        cpu += d["cpu_s"]
    return rows, cpu


def counts(rows):
    oc = {k: 0 for k in ("inv_fix", "mark_fix", "both_lost", "extinct", "censored")}
    for r in rows:
        oc[r["outcome"]] += 1
    return oc


def stage0():
    s0, spent = {}, 0.0
    for arm in ("T", "X"):
        k = 0
        while True:
            batch = []
            for _ in range(WORKERS):
                if k * JOB >= S0_MAX:
                    break
                batch.append(("stage0", arm, True, S0_SEED[arm] + k * JOB, RAW / "stage0" / f"{arm}_{k:04d}.json"))
                k += 1
            _pool(_a_job, batch)
            rows, cpu = read_jobs("stage0", arm, range(k))
            oc = counts(rows)
            if oc["inv_fix"] + oc["mark_fix"] >= S0_FIX or k * JOB >= S0_MAX:
                break
        oc = counts(rows)
        fix = oc["inv_fix"] + oc["mark_fix"]
        K0 = len(rows)
        lo = beta_dist.ppf(0.025, fix, K0 - fix + 1) if fix else 0.0
        hi = beta_dist.ppf(0.975, fix + 1, K0 - fix)
        rho_lo = lo / 2
        K = int(min(K_MAX, math.ceil(TARGET_MARKER_FIX / rho_lo / JOB) * JOB)) if rho_lo > 0 else 0
        p_block = binomtest(oc["inv_fix"], fix, 0.5).pvalue if fix else 1.0
        spent += cpu / 3600
        s0[arm] = dict(trials=K0, jobs=k, outcomes=oc, fixations=fix, rho_M=fix / K0 / 2, rho_M_ci=[lo / 2, hi / 2],
                       K=K, censored_share=oc["censored"] / K0, extinct_share=oc["extinct"] / K0,
                       block_p_two_sided=float(p_block), cpu_h=cpu / 3600, cpu_s_per_trial=cpu / K0,
                       resolves=bool(oc["censored"] / K0 <= 0.01 and fix >= 10))
    block_ok = all(s0[a]["block_p_two_sided"] >= CAL_P for a in s0)
    out = dict(arms=s0, block_ok=block_ok, spent_cpu_h=spent,
               verdict="OK" if block_ok else "STOP: block position biases the comparison",
               code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "stage0_summary.json", out)
    print(json.dumps(out, indent=1))


def plan():
    s0 = _load("stage0_summary.json")
    K = {arm: (s0["arms"][arm]["K"] if s0["arms"][arm]["resolves"] else 0) for arm in ("T", "X")}
    jobs = [(arm, k) for arm in ("T", "X") for k in range(K[arm] // JOB)]
    order = np.random.default_rng(2).permutation(len(jobs))
    jobs = [jobs[i] for i in order]
    half, seen = [], {}
    for arm, k in jobs:
        if seen.get(arm, 0) < math.ceil(K[arm] // JOB / 2):
            half.append((arm, k))
            seen[arm] = seen.get(arm, 0) + 1
    return K, jobs, half


def _a_args(arm, k):
    return ("partA", arm, False, A_SEED[arm] + k * JOB, RAW / "partA" / f"{arm}_{k:04d}.json")


def stage_a1():
    K, jobs, half = plan()
    _save_json(DATA / "plan.json", dict(K=K, code_sha=code_sha()))
    _pool(_a_job, [_a_args(arm, k) for arm, k in half])


def growth(rows, t=T_PRIMARY):
    d = sum(r["sizes"][str(t)][0] for r in rows)
    m = sum(r["sizes"][str(t)][1] for r in rows)
    return d / m if m else math.inf


def stage_interim():
    K, jobs, half = plan()
    s0 = _load("stage0_summary.json")
    res, proj = {}, s0["spent_cpu_h"]
    for arm in ("T", "X"):
        ks = [k for a, k in half if a == arm]
        if not ks:
            res[arm] = dict(stopped="not run (K = 0)")
            continue
        rows, cpu = read_jobs("partA", arm, ks)
        oc = counts(rows)
        R = growth(rows)
        proj += cpu / len(rows) * K[arm] / 3600
        stop = arm == "T" and oc["inv_fix"] <= oc["mark_fix"] and R <= 1.0
        res[arm] = dict(outcomes=oc, R=R, stopped="futility" if stop else None)
    proj += 2 * len(C_SEEDS) * 400 / 3600          # Part C at its benchmark upper bound (400 CPU-s per run)
    out = dict(arms=res, projected_total_cpu_h=proj, budget_stop=proj > BUDGET_CPU_H, code_sha=code_sha())
    _save_json(DATA / "interim.json", out)
    print(json.dumps(out, indent=1))


def stage_a2():
    it = _load("interim.json")
    if it["budget_stop"]:
        raise RuntimeError("budget stop at the interim check")
    K, jobs, half = plan()
    hs = set(half)
    _pool(_a_job, [_a_args(arm, k) for arm, k in jobs if (arm, k) not in hs and it["arms"][arm].get("stopped") is None])


# ------------------------------------------------------------------ Part B

def _b_mix(seed):
    return dict(seed=seed, **V.run_mixed(seed))


def _b_pure(kind, seed):
    return dict(kind=kind, seed=seed, **V.run_pure(kind, seed))


def stage_b():
    with ProcessPoolExecutor(WORKERS) as ex:
        mix = list(ex.map(_b_mix, B_MIX_SEEDS))
        pure = list(ex.map(_b_pure, ["C"] * len(B_PURE_SEEDS) + ["D"] * len(B_PURE_SEEDS),
                           B_PURE_SEEDS + B_PURE_SEEDS))
    _save_json(DATA / "partB.json", dict(mix=mix, pure=pure, code_sha=code_sha(), commit=git_commit()))


# ------------------------------------------------------------------ Part C

def _c_job(arm, seed):
    path = RAW / "partC" / f"{arm}_{seed}.npz"
    if path.exists():
        d = np.load(path)
        if str(d["code_sha"]) != code_sha():
            raise RuntimeError(f"{path.name}: other code")
        return path.name
    r = V.run_level1(arm, seed)
    path.parent.mkdir(parents=True, exist_ok=True)
    imm = np.array([(t, 0 if k == "D0" else 1, g) for t, k, g in r["imm"]], np.float64).reshape(-1, 3)
    tmp = path.with_name(path.stem + ".tmp.npz")
    np.savez_compressed(tmp, mean_g=r["mean_g"], rows=r["rows"], imm=imm, extinct_at=r["extinct_at"],
                        cpu_s=r["cpu_s"], code_sha=code_sha())
    os.replace(tmp, path)
    return path.name


def stage_c():
    _pool(_c_job, [(arm, s) for s in C_SEEDS for arm in ("T", "X")])


# ------------------------------------------------------------------ analysis

def boot_sums(rows, rng, t=T_PRIMARY):
    """Bootstrap over trials: per resample the summed discriminator-group and marker-group sizes at t."""
    d = np.array([r["sizes"][str(t)][0] for r in rows], float)
    m = np.array([r["sizes"][str(t)][1] for r in rows], float)
    idx = rng.integers(0, len(d), (BOOT, len(d)))
    return d[idx].sum(1), m[idx].sum(1)


def ratio_vals(sd, sm, undefined):
    """sd / sm per resample; x / 0 = inf; 0 / 0 = `undefined` (the value that counts against a pass)."""
    out = np.full(len(sd), float(undefined))
    ok = sm > 0
    out[ok] = sd[ok] / sm[ok]
    out[(~ok) & (sd > 0)] = np.inf
    return out


def ratio_of_ratios(sT, sX):
    """R_T / R_X per resample (arms resampled independently); any undefined R_T or R_X (0 / 0), or inf / inf,
    counts as 0 (against a pass)."""
    rT = ratio_vals(*sT, np.nan)
    rX = ratio_vals(*sX, np.nan)
    out = np.zeros(len(rT))
    ok = ~np.isnan(rT) & ~np.isnan(rX) & ~(np.isinf(rT) & np.isinf(rX))
    with np.errstate(divide="ignore", invalid="ignore"):
        q = np.where(rX[ok] > 0, rT[ok] / np.where(rX[ok] > 0, rX[ok], 1.0), np.where(rT[ok] > 0, np.inf, 0.0))
    out[ok] = q
    return out


def _q(x, p):
    return float(np.quantile(x, p, method="inverted_cdf"))


def analyse_a(K, half, it):
    """Part A criteria. R = sum of discriminator-group sizes / sum of marker-group sizes at T_PRIMARY."""
    s0 = _load("stage0_summary.json")
    lasts = json.loads(LASTS_ANALYSIS.read_text())
    if lasts["code_sha"] != LASTS_SHA:
        raise RuntimeError("lasts analysis from other code")
    res, incon = {}, []
    if it["budget_stop"]:
        incon.append("budget stop at the interim check")
    boot = {}
    for arm in ("T", "X"):
        if not s0["arms"][arm]["resolves"]:
            incon.append(f"{arm}: neutral trials do not finish (Stage 0)")
            continue
        stopped = it["arms"][arm].get("stopped")
        _, jobs, _ = plan()
        src = half if (stopped or it["budget_stop"]) else jobs
        ks = sorted(k for a, k in src if a == arm)
        rows, cpu = read_jobs("partA", arm, ks)
        oc = counts(rows)
        sums = boot_sums(rows, np.random.default_rng(0 if arm == "T" else 1))
        boot[arm] = sums
        lo_v = ratio_vals(*sums, 0.0 if arm == "T" else np.inf)       # 0 / 0 counts against (a) and (c1)
        hi_v = ratio_vals(*sums, np.inf)
        res[arm] = dict(K=len(rows), outcomes=oc, R=growth(rows), R_ci=[_q(lo_v, 0.025), _q(hi_v, 0.975)],
                        R_report={str(t): growth(rows, t) for t in V.T_GROWTH}, extinct_share=oc["extinct"] / len(rows),
                        stopped=stopped, cpu_h=cpu / 3600)
        if oc["extinct"] / len(rows) > 0.01:
            incon.append(f"{arm}: more than 1% of trials extinct")
    if incon:
        return dict(arms=res, verdict="inconclusive: " + "; ".join(incon))
    if res["T"]["stopped"] == "futility":
        return dict(arms=res, verdict="failed (stopped for futility)")
    T, X = res["T"], res["X"]
    fC, fM, u = T["outcomes"]["inv_fix"], T["outcomes"]["mark_fix"], T["outcomes"]["censored"]
    p_b = binomtest(fC, fC + fM + u, 0.5, alternative="greater").pvalue if fC + fM + u else 1.0
    # (b2): per-founder rate of the discriminator group against the lasts test's single D0 and Dhalf founders (T arm)
    rho_c_lo = (beta_dist.ppf(0.025, fC, T["K"] - fC + 1) if fC else 0.0) / V.F     # group rate / F
    rho_d = {}
    for inv in ("D0", "Dhalf"):
        c = lasts["combos"][f"T_{inv}"]
        x = c["outcomes"]["inv_fix"] + c["outcomes"]["censored"]
        rho_d[inv] = float(beta_dist.ppf(0.975, x + 1, c["K"] - x))
    ratio = ratio_of_ratios(boot["T"], boot["X"])
    crit = {
        "(a) T: lower bound of R_T > 1": T["R_ci"][0] > 1.0,
        "(b) T: discriminator group fixes more often than markers (censored as marker fixations), p < 0.05": p_b < ALPHA,
        "(b2) T: per-founder fixation rate above rho_D of D0 and Dhalf": all(rho_c_lo > v for v in rho_d.values()),
        "(c1) X: lower bound of R_X <= 1": X["R_ci"][0] <= 1.0,
        "(c2) lower bound of R_T / R_X > 1": _q(ratio, 0.025) > 1.0,
    }
    verdict = "passed" if all(crit.values()) else "failed: " + ", ".join(k.split(":")[0] for k, v in crit.items() if not v)
    return dict(arms=res, p_b=float(p_b), rho_c_per_founder_lo=float(rho_c_lo), rho_d_hi=rho_d,
                R_T_over_R_X_lo=_q(ratio, 0.025), criteria=crit, verdict=verdict)


def analyse_b():
    d = _load("partB.json")
    sh = np.array([r["share"] for r in d["mix"]])
    rng = np.random.default_rng(0)
    bm = np.array([sh[rng.integers(0, len(sh), len(sh))].mean() for _ in range(BOOT)])
    c = np.array([r["mean_n"] for r in d["pure"] if r["kind"] == "C"])
    dd = np.array([r["mean_n"] for r in d["pure"] if r["kind"] == "D"])
    rng = np.random.default_rng(1)
    bd = np.array([c[rng.integers(0, len(c), len(c))].mean() - dd[rng.integers(0, len(dd), len(dd))].mean()
                   for _ in range(BOOT)])
    within = _q(bm, 0.975) < 0.5
    group = _q(bd, 0.025) > 0.0
    return dict(mean_share=float(sh.mean()), share_hi=_q(bm, 0.975), within_group_disadvantage=bool(within),
                mean_n_all_disc=float(c.mean()), mean_n_all_alld=float(dd.mean()), diff_lo=_q(bd, 0.025),
                group_benefit=bool(group), dilemma="yes" if within and group else "not shown at 320 cells",
                extinct_mix=int(sum(r["extinct"] for r in d["mix"])))


def run_summary(path):
    d = np.load(path)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{path.name}: other code")
    return summarise(d["mean_g"], int(d["extinct_at"]), d["rows"], float(d["cpu_s"]))


def summarise(mean_g, extinct_at, rows, cpu_s):
    """Rise and hold of one Part C run. A run that dies out does not hold; whether it had risen before is counted
    from the states it lived (so a run that rose and then died out is a risen run that failed)."""
    g = np.asarray(mean_g, np.float64)
    ext = extinct_at >= 0 or bool(np.isnan(g).any())
    live = g[: int(np.argmax(np.isnan(g)))] if np.isnan(g).any() else g
    w = V.window_means(live) if len(live) >= 1000 else np.zeros(0)       # w[i] is w(s) for s = i + 1000
    risen = bool((w[: RISE_BY - 1000 + 1] >= FLOOR).any())
    if ext:
        return dict(extinct=True, risen=risen, holds=False, last5000=float("nan"), cpu_s=cpu_s)
    holds = bool((w[HOLD_FROM - 1000:] >= FLOOR).all() and g[-100:].mean() >= FLOOR)
    after = w[HOLD_FROM - 1000:]
    return dict(extinct=False, risen=risen, holds=holds, last5000=float(g[-L2_LAST:].mean()),
                min_w_after=float(after.min()), dips=int(((after[:-1] >= FLOOR) & (after[1:] < FLOOR)).sum()),
                max_d0=int(rows[:, 7].max()) if len(rows) else 0, max_dhalf=int(rows[:, 8].max()) if len(rows) else 0,
                cpu_s=cpu_s)


def c_criteria(T, X):
    risen = [r for r in T if r["risen"]]
    hold_risen = sum(r["holds"] for r in risen)
    hT, hX = sum(r["holds"] for r in T), sum(r["holds"] for r in X)
    below = sum((not r["extinct"]) and r["last5000"] < FLOOR for r in X)
    p3 = fisher_exact([[hT, len(T) - hT], [hX, len(X) - hX]], alternative="greater")[1]
    crit = {
        "(L1) T: at least 10 runs rose, and at least 90% of the risen runs hold": bool(len(risen) >= L1_MIN_RISEN
                                                                                      and hold_risen >= math.ceil(L1_SHARE * len(risen))),
        "(L2) X: mean g over the last 5,000 states below the floor in at least 90% of runs": bool(below >= math.ceil(L2_SHARE * len(X))),
        "(L3) T holds in more runs than X: Fisher one-sided p < 0.01": bool(p3 < L3_P),
    }
    verdict = "passed" if all(crit.values()) else "failed: " + ", ".join(k.split(":")[0] for k, v in crit.items() if not v)
    return dict(risen=len(risen), holds_of_risen=hold_risen, holds_T=hT, holds_X=hX, below_floor_X=below,
                p_L3=float(p3), strict_reading_share_T_hold=hT / len(T), criteria=crit, verdict=verdict)


def analyse_c():
    s = {arm: [run_summary(RAW / "partC" / f"{arm}_{seed}.npz") for seed in C_SEEDS] for arm in ("T", "X")}
    T, X = s["T"], s["X"]
    out = c_criteria(T, X)
    out.update(T_runs=len(T), X_runs=len(X), extinct_T=sum(r["extinct"] for r in T), extinct_X=sum(r["extinct"] for r in X),
               dips_T=[r.get("dips") for r in T], min_w_after_T=[r.get("min_w_after") for r in T],
               cpu_h=sum(r["cpu_s"] for r in T + X) / 3600)
    return out


def label_of(a, b, c):
    if a["verdict"] == "passed" and c["verdict"] == "passed":
        return f"level 1 at 320 cells, against D0 and Dhalf, dilemma: {b['dilemma']}"
    parts = ["lasts passed (2026-12-22)"] + (["arises passed"] if a["verdict"] == "passed" else [])
    return "level 2 at 320 cells (" + ", ".join(parts) + f"), dilemma: {b['dilemma']}"


def analyse():
    K, jobs, half = plan()
    it = _load("interim.json")
    a = analyse_a(K, half, it)
    b = analyse_b()
    c = analyse_c()
    out = dict(partA=a, partB=b, partC=c, label=label_of(a, b, c), code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print(json.dumps(out, indent=1, default=str))


def part_a_done():
    """True once Part A is finished as registered: every a2 job exists, or a2 was not to run (budget stop, futility)."""
    it = _load("interim.json")
    K, jobs, half = plan()
    hs = set(half)
    for arm, k in jobs:
        if (arm, k) in hs or it["budget_stop"] or it["arms"][arm].get("stopped") is not None:
            continue
        if not (RAW / "partA" / f"{arm}_{k:04d}.json").exists():
            return False
    return True


def main(stage):
    """Each stage refuses to start before the stages it follows are complete (registered order)."""
    if stage == "0":
        return stage0()
    s0 = _load("stage0_summary.json")
    if s0["verdict"] != "OK":
        raise RuntimeError("Stage 0 did not pass")
    if stage == "a1":
        return stage_a1()
    _load("plan.json")
    if stage == "interim":
        return stage_interim()
    it = _load("interim.json")
    if stage == "a2":
        return stage_a2()
    if not part_a_done():
        raise RuntimeError("Part A is not finished")
    if stage == "B":
        return stage_b()
    _load("partB.json")
    if stage == "C":
        return stage_c()
    if stage == "analyse":
        missing = [f"{a}_{sd}" for sd in C_SEEDS for a in ("T", "X") if not (RAW / "partC" / f"{a}_{sd}.npz").exists()]
        if missing:
            raise RuntimeError(f"Part C not finished ({len(missing)} runs missing)")
        return analyse()
    raise ValueError(stage)


if __name__ == "__main__":
    main(sys.argv[1])
