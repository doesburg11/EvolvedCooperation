"""Runner and analysis of the indirect-reciprocity lasts test (ecological_models/level2_lasts_ir/README.md).

From the repo root, per stage (each refuses to start without the previous stage's summary):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts.run_lasts <stage>

Stages, in order:
  burnin    five resident burn-ins (gate: every burn-in meets rung 17b's takeover rule on its last 1,000 states) and
            their stationarity references (mutation off, G_MAX states; floor on every 1,000-state window).
  0         neutral calibration per arm: trials with two marker founders, in jobs of JOB trials, until S0_FIX
            fixations or S0_MAX trials; gives rho_M, K per arm, and the block-position check.
  2a        Part 2, first half of every combination's jobs (registered random launch order).
  interim   futility (T combinations) and budget check on the 2a jobs.
  2b        second half, only for combinations not stopped.
  analyse   registered criteria.
Raw output: ~/simulation_results/ir_lasts/ (one JSON file per job of JOB trials); summaries in data/.
"""

from __future__ import annotations

import hashlib
import inspect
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
from scipy.stats import binomtest

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level2_lasts import lasts as L

HERE = Path(__file__).resolve().parent
RAW = Path.home() / "simulation_results" / "ir_lasts"
DATA = HERE / "data"
WORKERS = 30

BURN_SEEDS = (7100, 7101, 7102, 7103, 7104)
STAT_SEED_OFFSET = 5_000_011
JOB = 100                                   # trials per job (one output file)
S0_FIX, S0_MAX = 40, 30_000                 # Stage 0: fixations wanted, trial cap per arm
S0_SEED = {"T": 7_000_000, "X": 7_500_000}
P2_SEED = 8_000_000                         # + 100_000 * combination index + trial index
COMBOS = [(arm, inv) for inv in ("D0", "Dhalf", "ALLC") for arm in ("T", "X")]
TARGET_MARKER_FIX = 40                      # expected marker fixations at Stage 0's lower bound
K_MAX = 40_000
T_PRIMARY = 200                             # growth horizon (states)
BUDGET_CPU_H = 250.0
S0_BUDGET_CPU_H = 40.0                      # burn-ins, references and Stage 0 together
BOOT, BOOT_SEED = 10_000, 0
CONTROL_NOT_APPLICABLE = ("ALLC",)          # (c1), (c2) reported descriptively for these invaders
ALPHA = 0.05
FLOOR_DROP = 0.05                           # stationarity: window mean g >= start mean g - 0.05
CAL_P = 0.05                                # Stage 0 block-position check (two-sided)


def _r17_settings():
    """The imported rung-17b runner constants the model is called with (part of the frozen experiment)."""
    names = ("Q", "O", "E", "A", "K", "B_", "C_", "S_", "P_EMP", "R_REP", "MEMORY", "LAM", "KAPPA", "STARVE",
             "THETA", "RO", "FCAP", "SHARE", "FORAGE", "PDEATH", "CATCH", "SIGMA", "RAND_PLACE")
    return {k: getattr(L.R17, k) for k in names}


def code_sha():
    """Identity of the frozen experiment: model, trial code, the job function and every registered setting."""
    src = (HERE / "model.py").read_bytes() + (HERE / "lasts.py").read_bytes()
    settings = json.dumps(dict(BURN_SEEDS=BURN_SEEDS, JOB=JOB, S0_FIX=S0_FIX, S0_MAX=S0_MAX, S0_SEED=S0_SEED,
                               P2_SEED=P2_SEED, COMBOS=COMBOS, TARGET=TARGET_MARKER_FIX, K_MAX=K_MAX,
                               T_PRIMARY=T_PRIMARY, BUDGET=BUDGET_CPU_H, S0_BUDGET=S0_BUDGET_CPU_H, GRID=L.GRID,
                               FOOD=L.FOOD, G_MAX=L.G_MAX, START=L.START, MU_BURN=L.MU_BURN, BURN_GENS=L.BURN_GENS,
                               CHUNK=L.CHUNK, T_GROWTH=L.T_GROWTH, STAT=STAT_SEED_OFFSET, R17=_r17_settings(),
                               ALPHA=ALPHA, FLOOR_DROP=FLOOR_DROP, CAL_P=CAL_P, BOOT=BOOT, BOOT_SEED=BOOT_SEED,
                               CONTROL_NOT_APPLICABLE=CONTROL_NOT_APPLICABLE, INVADERS=L.INVADERS),
                          sort_keys=True)
    return hashlib.sha256(src + settings.encode() + inspect.getsource(_trial_job).encode()).hexdigest()[:16]


def git_commit():
    return subprocess.run(["git", "-C", str(HERE.parents[4]), "rev-parse", "HEAD"], capture_output=True,
                          text=True).stdout.strip()


def _save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, path)


# ------------------------------------------------------------------ burn-ins and stationarity

def _burn_job(seed):
    t_burn = time.process_time()
    st, gs, c, gh = L.burnin(seed)
    np.savez_compressed(RAW / "burnin" / f"state_{seed}.npz", na=st[0], nc=st[1], VT=st[2], Ecar=st[3], pos=st[4],
                        grid=st[5], stock=st[6], G=st[7], Bg=st[8], code_sha=code_sha())
    burn_cpu = time.process_time() - t_burn
    w = gs[-1000:]
    gh_last = gh[-1000:].sum(0)
    # stationarity reference: all individuals relabelled resident, mutation off, G_MAX states
    res_state = (0, 0) + st[2:]
    t0 = time.process_time()
    means = []
    state = res_state
    t = 0
    while t < L.G_MAX:
        n_ = min(5000, L.G_MAX - t)
        out = L.M.run_sp(L.R17.Q, L.R17.O, L.R17.E, L.R17.A, 0.0, None, 0, seed + STAT_SEED_OFFSET, L.GRID,
                         return_state=True, init=state, reseed=(t == 0), **L._kw(n_))
        if out[10] >= 0:
            raise RuntimeError("stationarity reference died out")
        means.extend(np.asarray(out[22])[1:, 0].tolist())
        state = L.state_of(out)
        t += n_
    m = np.asarray(means)
    win = np.convolve(m, np.ones(1000) / 1000, mode="valid")
    start_g = float(np.asarray(st[7]).mean())
    return dict(seed=seed, mean_g_last1000=float(w[:, 0].mean()), mean_b_last1000=float(w[:, 1].mean()),
                disc_share_last1000=float(w[:, 2].mean()), n_end=int(c[-1, 2]),
                takeover_rule=bool(not np.isnan(w).any() and w[:, 0].mean() >= 0.8 and w[:, 2].mean() >= 0.8),
                refusal_share_last1000=float(gh_last[3] / (gh_last[3] + gh_last[5])),
                start_mean_g=start_g, min_window_g=float(win.min()),
                stationary=bool(win.min() >= start_g - FLOOR_DROP),
                stat_cpu_s=time.process_time() - t0 + burn_cpu)


def stage_burnin():
    (RAW / "burnin").mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(len(BURN_SEEDS)) as ex:
        rows = list(ex.map(_burn_job, BURN_SEEDS))
    gate = all(r["takeover_rule"] for r in rows)
    stationary = all(r["stationary"] for r in rows)
    out = dict(burnins=rows, gate=gate, stationary=stationary,
               verdict="OK" if gate else "STOP: a resident does not keep helping at this size",
               code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "burnin_summary.json", out)
    print(json.dumps(out, indent=1))


def load_state(i):
    d = np.load(RAW / "burnin" / f"state_{BURN_SEEDS[i % len(BURN_SEEDS)]}.npz")
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError("saved resident state from other code or settings")
    return (int(d["na"]), int(d["nc"]), d["VT"], d["Ecar"], d["pos"], d["grid"], d["stock"], d["G"], d["Bg"])


# ------------------------------------------------------------------ trials

def _trial_job(tag, arm, inv, first_seed, first_index, path):
    """JOB trials with seeds first_seed .. first_seed + JOB - 1; trial index i uses burn-in i mod 5."""
    if path.exists():
        if json.loads(path.read_text())["code_sha"] != code_sha():
            raise RuntimeError(f"{path.name}: existing output from other code or settings")
        return path.name
    rows = []
    t0 = time.process_time()
    for j in range(JOB):
        seed = first_seed + j
        idx = first_index + j
        rng = np.random.default_rng(seed + 2_000_003)
        init, (i_slot, m_slot) = L.trial_state(load_state(idx), inv, rng)
        r = L.run_trial(init, arm, seed)
        validate_trial(r)
        r.update(seed=seed, index=idx, burnin=BURN_SEEDS[idx % len(BURN_SEEDS)], slots=[i_slot, m_slot])
        rows.append(r)
    _save_json(path, dict(tag=tag, arm=arm, inv=inv, rows=rows, code_sha=code_sha(), commit=git_commit(),
                          cpu_s=time.process_time() - t0))
    return path.name


def validate_trial(r):
    if r["outcome"] not in ("inv_fix", "mark_fix", "both_lost", "extinct", "censored"):
        raise ValueError("outcome")
    if not (0 < r["t_end"] <= L.G_MAX):
        raise ValueError("t_end")
    for t, (a, m, n) in r["sizes"].items():
        if a < 0 or m < 0 or a + m > n:
            raise ValueError("sizes")
    if r["outcome"] == "censored" and r["t_end"] != L.G_MAX:
        raise ValueError("censored before G_MAX")


def _pool(todo):
    todo = list(todo)
    if not todo:
        return
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(_trial_job, *a) for a in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for f in done:
                print("finished", f.result(), flush=True)      # a failure raises here: no new submissions
                if nxt < len(todo):
                    live.add(ex.submit(_trial_job, *todo[nxt]))
                    nxt += 1


def read_jobs(tag, arm, inv, n_jobs):
    rows, cpu = [], 0.0
    for k in range(n_jobs):
        p = RAW / tag / f"{arm}_{inv}_{k:04d}.json"
        d = json.loads(p.read_text())
        if d["code_sha"] != code_sha():
            raise RuntimeError(f"{p.name}: other code")
        rows.extend(d["rows"])
        cpu += d["cpu_s"]
    return rows, cpu


def counts(rows):
    oc = {k: 0 for k in ("inv_fix", "mark_fix", "both_lost", "extinct", "censored")}
    for r in rows:
        oc[r["outcome"]] += 1
    return oc


# ------------------------------------------------------------------ Stage 0

def stage0():
    s0 = {}
    burn = json.loads((DATA / "burnin_summary.json").read_text())
    spent = sum(r["stat_cpu_s"] for r in burn["burnins"]) / 3600
    for arm in ("T", "X"):
        k = 0
        budget_stop = False
        rows, cpu = [], 0.0
        while True:
            if spent + cpu / 3600 > S0_BUDGET_CPU_H:      # checked before every launch, also of the next arm
                budget_stop = True
                break
            batch = []
            for _ in range(WORKERS):
                if k * JOB >= S0_MAX:
                    break
                batch.append(("stage0", arm, "M", S0_SEED[arm] + k * JOB, k * JOB,
                              RAW / "stage0" / f"{arm}_M_{k:04d}.json"))
                k += 1
            _pool(batch)
            rows, cpu = read_jobs("stage0", arm, "M", k)
            oc = counts(rows)
            fix = oc["inv_fix"] + oc["mark_fix"]
            if fix >= S0_FIX or k * JOB >= S0_MAX:
                break
        spent += cpu / 3600
        if not rows:
            s0[arm] = dict(trials=0, jobs=0, budget_stop=True, resolves=False, K=0, cpu_h=0.0, cpu_s_per_trial=0.0,
                           block_p_two_sided=1.0)
            continue
        oc = counts(rows)
        fix = oc["inv_fix"] + oc["mark_fix"]
        K0 = len(rows)
        lo, hi = (beta_dist.ppf(0.025, fix, K0 - fix + 1) if fix else 0.0,
                  beta_dist.ppf(0.975, fix + 1, K0 - fix))
        rho_lo = lo / 2
        K = int(min(K_MAX, math.ceil(TARGET_MARKER_FIX / rho_lo / JOB) * JOB)) if rho_lo > 0 else 0
        p_block = binomtest(oc["inv_fix"], fix, 0.5).pvalue if fix else 1.0
        g_a = sum(r["sizes"][str(T_PRIMARY)][0] for r in rows)
        g_m = sum(r["sizes"][str(T_PRIMARY)][1] for r in rows)
        s0[arm] = dict(trials=K0, jobs=k, outcomes=oc, fixations=fix, rho_M=fix / K0 / 2,
                       rho_M_ci=[lo / 2, hi / 2], K=K, censored_share=oc["censored"] / K0,
                       extinct_share=oc["extinct"] / K0, block_p_two_sided=float(p_block),
                       growth_ratio_blockA_over_blockC=(g_a / g_m) if g_m else None,
                       cpu_h=cpu / 3600, cpu_s_per_trial=cpu / K0,
                       budget_stop=budget_stop,
                       resolves=bool(oc["censored"] / K0 <= 0.01 and fix >= 10 and not budget_stop))
    block_ok = all(s0[a]["block_p_two_sided"] >= CAL_P for a in s0)
    out = dict(arms=s0, block_ok=block_ok,
               verdict="OK" if block_ok else "STOP: block position biases the comparison",
               code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "stage0_summary.json", out)
    print(json.dumps(out, indent=1))


# ------------------------------------------------------------------ Part 2

def plan():
    s0 = json.loads((DATA / "stage0_summary.json").read_text())
    burn = json.loads((DATA / "burnin_summary.json").read_text())
    spent = sum(r["stat_cpu_s"] for r in burn["burnins"]) / 3600 + sum(s0["arms"][a]["cpu_h"] for a in ("T", "X"))
    K = {}
    for ci, (arm, inv) in enumerate(COMBOS):
        K[(arm, inv)] = s0["arms"][arm]["K"] if s0["arms"][arm]["resolves"] else 0
    proj = sum(K[c] * s0["arms"][c[0]]["cpu_s_per_trial"] for c in K) / 3600
    remaining = max(0.0, BUDGET_CPU_H - spent)
    factor = min(1.0, remaining / proj) if proj > 0 else 1.0
    if factor < 1.0:
        K = {c: max(0, int(K[c] * factor) // JOB * JOB) for c in K}
    jobs = []
    for ci, c in enumerate(COMBOS):
        for k in range(K[c] // JOB):
            jobs.append((ci, k))
    order = np.random.default_rng(1).permutation(len(jobs))
    jobs = [jobs[i] for i in order]
    return K, jobs, dict(spent_cpu_h=spent, projected_cpu_h=proj, factor=factor)


def _job_args(ci, k):
    arm, inv = COMBOS[ci]
    return ("part2", arm, inv, P2_SEED + 100_000 * ci + k * JOB, k * JOB, RAW / "part2" / f"{arm}_{inv}_{k:04d}.json")


def first_half(K, jobs):
    """Per combination, the first half (by the registered launch order) of its jobs."""
    seen, half = {}, []
    for ci, k in jobs:
        n_c = K[COMBOS[ci]] // JOB
        if seen.get(ci, 0) < math.ceil(n_c / 2):
            half.append((ci, k))
            seen[ci] = seen.get(ci, 0) + 1
    return half


def stage2a():
    K, jobs, info = plan()
    _save_json(DATA / "plan.json", dict(K={f"{a}_{i}": v for (a, i), v in K.items()}, **info))
    _pool([_job_args(ci, k) for ci, k in first_half(K, jobs)])


def _rows_of(ci, ks):
    arm, inv = COMBOS[ci]
    rows, cpu = [], 0.0
    for k in ks:
        d = json.loads((RAW / "part2" / f"{arm}_{inv}_{k:04d}.json").read_text())
        if d["code_sha"] != code_sha():
            raise RuntimeError("other code")
        rows.extend(d["rows"])
        cpu += d["cpu_s"]
    return rows, cpu


def growth_ratio(rows):
    a = sum(r["sizes"][str(T_PRIMARY)][0] for r in rows)
    m = sum(r["sizes"][str(T_PRIMARY)][1] for r in rows)
    return a / m if m else math.inf


def stage_interim():
    K, jobs, _ = plan()
    half = first_half(K, jobs)
    res, cpu_total, proj = {}, 0.0, 0.0
    for ci, c in enumerate(COMBOS):
        ks = [k for cj, k in half if cj == ci]
        if not ks:
            res[f"{c[0]}_{c[1]}"] = dict(stopped="not run (K = 0)")
            continue
        rows, cpu = _rows_of(ci, ks)
        cpu_total += cpu
        oc = counts(rows)
        R = growth_ratio(rows)
        per = cpu / len(rows)
        proj += per * K[c]
        stop = c[0] == "T" and oc["inv_fix"] >= oc["mark_fix"] and R >= 1.0
        res[f"{c[0]}_{c[1]}"] = dict(outcomes=oc, R=R, cpu_s_per_trial=per,
                                     stopped="futility" if stop else None)
    burn = json.loads((DATA / "burnin_summary.json").read_text())
    s0 = json.loads((DATA / "stage0_summary.json").read_text())
    spent0 = sum(r["stat_cpu_s"] for r in burn["burnins"]) / 3600 + sum(s0["arms"][a]["cpu_h"] for a in ("T", "X"))
    total = spent0 + proj / 3600
    budget_stop = total > BUDGET_CPU_H
    out = dict(combos=res, projected_total_cpu_h=total, budget_stop=budget_stop, code_sha=code_sha())
    _save_json(DATA / "interim.json", out)
    print(json.dumps(out, indent=1))


def load_interim():
    it = json.loads((DATA / "interim.json").read_text())
    if it["code_sha"] != code_sha():
        raise RuntimeError("interim summary from other code or settings")
    return it


def stage2b():
    it = load_interim()
    if it["budget_stop"]:
        raise RuntimeError("budget stop at the interim check")
    K, jobs, _ = plan()
    half = set(first_half(K, jobs))
    todo = [(ci, k) for ci, k in jobs if (ci, k) not in half
            and it["combos"][f"{COMBOS[ci][0]}_{COMBOS[ci][1]}"].get("stopped") is None]
    _pool([_job_args(ci, k) for ci, k in todo])


# ------------------------------------------------------------------ analysis

def boot_ratio(rows, rng):
    a = np.array([r["sizes"][str(T_PRIMARY)][0] for r in rows], float)
    m = np.array([r["sizes"][str(T_PRIMARY)][1] for r in rows], float)
    n = len(a)
    lo_vals, hi_vals = np.empty(BOOT), np.empty(BOOT)
    for b in range(BOOT):
        idx = rng.integers(0, n, n)
        sa, sm = a[idx].sum(), m[idx].sum()
        if sm == 0:
            hi_vals[b], lo_vals[b] = np.inf, 0.0             # 0/0 or x/0 counted against a pass either way
        else:
            hi_vals[b] = lo_vals[b] = sa / sm
    return (float(np.quantile(lo_vals, 0.025, method="inverted_cdf")),
            float(np.quantile(hi_vals, 0.975, method="inverted_cdf")))


def fixation_status(side, fI, fM, u):
    """Registered fixation criterion with censored trials assigned both ways: 'pass' if it holds with every censored
    trial counted against it (T also needs at least 10 marker fixations), 'fail' if it misses even with every censored
    trial counted for it, otherwise 'inconclusive'. Returns (status, p ordinary, p adverse, p favourable)."""
    def p_less(x, n):
        return binomtest(x, n, 0.5, alternative="less").pvalue if n else 1.0

    def p_greater(x, n):
        return binomtest(x, n, 0.5, alternative="greater").pvalue if n else 1.0
    if side == "T":
        p0, padv, pfav = p_less(fI, fI + fM), p_less(fI + u, fI + u + fM), p_less(fI, fI + fM + u)
        ok = padv < ALPHA and fM >= 10
    else:
        p0, padv, pfav = p_greater(fI, fI + fM), p_greater(fI, fI + fM + u), p_greater(fI + u, fI + u + fM)
        ok = padv < ALPHA
    status = "pass" if ok else ("fail" if pfav >= ALPHA else "inconclusive")
    return status, float(p0), float(padv), float(pfav)


def combo_result(rows, side, stopped):
    oc = counts(rows)
    lo, hi = boot_ratio(rows, np.random.default_rng(BOOT_SEED))
    R = growth_ratio(rows)
    growth = (hi < 1.0) if side == "T" else (lo > 1.0)
    fstat, p0, padv, pfav = fixation_status(side, oc["inv_fix"], oc["mark_fix"], oc["censored"])
    return dict(K=len(rows), outcomes=oc, R=R, R_ci=[lo, hi], growth="pass" if growth else "fail",
                fixation=fstat, p_fix=p0, p_fix_adverse=padv, p_fix_favourable=pfav,
                extinct_share=oc["extinct"] / len(rows) if rows else None, stopped=stopped,
                R_report={str(t): (sum(r["sizes"][str(t)][0] for r in rows) / max(1, sum(r["sizes"][str(t)][1]
                                                                                        for r in rows)))
                          for t in L.T_GROWTH})


def invader_verdict(inv, res, s0, stationary, budget_stop):
    """Registered verdict for one invader from its combination results (None: arm not run)."""
    arms = ("T",) if inv in CONTROL_NOT_APPLICABLE else ("T", "X")
    incon = []
    if budget_stop:
        incon.append("budget stop at the interim check")
    for arm in arms:
        d = res.get(f"{arm}_{inv}")
        if d is None:
            incon.append(f"{arm}: neutral trials do not finish (Stage 0)" if not s0["arms"][arm]["resolves"]
                         else f"{arm}: not run")
            continue
        if arm == "T" and not stationary:
            incon.append("T: resident not stationary")
        if d["extinct_share"] is not None and d["extinct_share"] > 0.01:
            incon.append(f"{arm}: more than 1% of trials extinct")
    if incon:
        return "inconclusive: " + "; ".join(incon)
    if res[f"T_{inv}"]["stopped"] == "futility":
        return "failed (stopped for futility)"
    crit = {"(a)": res[f"T_{inv}"]["growth"], "(b)": res[f"T_{inv}"]["fixation"]}
    if "X" in arms:
        crit.update({"(c1)": res[f"X_{inv}"]["growth"], "(c2)": res[f"X_{inv}"]["fixation"]})
    miss = [k for k, v in crit.items() if v == "fail"]
    if miss:
        ctrl = any(k in ("(c1)", "(c2)") for k in miss)
        return "failed: " + ", ".join(miss) + (" (the control did not separate)" if ctrl else "")
    undecided = [k for k, v in crit.items() if v == "inconclusive"]
    if undecided:
        return "inconclusive: " + ", ".join(undecided) + " undecided under the censoring bounds or too few marker fixations"
    return "passed"


def analyse():
    K, jobs, _ = plan()
    it = load_interim()
    s0 = json.loads((DATA / "stage0_summary.json").read_text())
    burn = json.loads((DATA / "burnin_summary.json").read_text())
    budget_stop = bool(it["budget_stop"])
    half = first_half(K, jobs)
    res = {}
    for ci, c in enumerate(COMBOS):
        key = f"{c[0]}_{c[1]}"
        if K[c] == 0:
            continue
        stopped = it["combos"][key].get("stopped")
        src = half if (stopped or budget_stop) else jobs
        ks = sorted(k for cj, k in src if cj == ci)
        rows, cpu = _rows_of(ci, ks)
        res[key] = combo_result(rows, c[0], stopped)
        res[key]["cpu_h"] = cpu / 3600
    verdicts = {inv: invader_verdict(inv, res, s0, burn["stationary"], budget_stop) for inv in ("D0", "Dhalf", "ALLC")}
    label = ("level 2 at 320 cells, against D0 and Dhalf" if verdicts["D0"] == verdicts["Dhalf"] == "passed"
             else "lasts not passed against D0 and Dhalf")
    out = dict(verdicts=verdicts, label=label,
               allc_note="ALLC is judged on (a) and (b) only; a pass is a partial test (no control can separate it)",
               combos=res, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print(json.dumps(out, indent=1))


def first_look():
    """About 10% of Part 2's jobs, fixed in advance: the first ceil(10%) of the registered launch order. Reports only
    when all of them have finished; informs the user's decision only."""
    K, jobs, _ = plan()
    look = first_half(K, jobs)[:math.ceil(0.1 * len(jobs))]      # inside stage 2a, in its launch order
    missing = [(ci, k) for ci, k in look if not (RAW / "part2" / f"{COMBOS[ci][0]}_{COMBOS[ci][1]}_{k:04d}.json").exists()]
    if missing:
        print(f"first look: {len(missing)} of {len(look)} jobs not finished yet")
        return
    out = {}
    for ci, c in enumerate(COMBOS):
        ks = [k for cj, k in look if cj == ci]
        if ks:
            rows, _ = _rows_of(ci, ks)
            out[f"{c[0]}_{c[1]}"] = dict(trials=len(rows), outcomes=counts(rows), R=growth_ratio(rows))
    _save_json(DATA / "first_look.json", out)
    print(json.dumps(out, indent=1))


def main(stage):
    if stage == "burnin":
        return stage_burnin()
    b = json.loads((DATA / "burnin_summary.json").read_text())
    if b["code_sha"] != code_sha():
        raise RuntimeError("burn-in summary from other code or settings")
    if b["verdict"] != "OK":
        raise RuntimeError("burn-in gate did not pass")
    if stage == "0":
        return stage0()
    s0 = json.loads((DATA / "stage0_summary.json").read_text())
    if s0["code_sha"] != code_sha():
        raise RuntimeError("Stage 0 summary from other code or settings")
    if s0["verdict"] != "OK":
        raise RuntimeError("Stage 0 did not pass")
    if stage == "2a":
        return stage2a()
    if stage == "interim":
        return stage_interim()
    if stage == "2b":
        return stage2b()
    if stage == "firstlook":
        return first_look()
    if stage == "analyse":
        return analyse()
    raise ValueError(stage)


if __name__ == "__main__":
    main(sys.argv[1])
