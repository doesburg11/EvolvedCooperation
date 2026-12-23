"""Runner and analysis of rung 17e (PREREGISTRATION.md in this folder).

From the repo root, per stage (each refuses to start before the stages it follows are complete):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit.run_moved <stage>

Stages, in order:
  partB    Part B with the moved benefit and its gate (pure-world gain within +-15, unpaid share at most 1%);
           if the gate fails the run stops: invalid
  seg2     all of Part 2 (arms R: not moved, M: moved; 200,000 states) and Part 1 (T, X, moved) to state 300,000,
           in one queue, Part 2 first
  budget   budget check (stop Part 1 if the projected total exceeds 200 CPU-hours); made once
  seg3     Part 1 to state 600,000, only if the budget check did not stop it
  analyse  claims C1 and C2, the population rule against X, verdicts
A user stop is recorded by writing data/user_stop.json; runs then halt at their next block boundary.
Raw output: ~/simulation_results/ir_rung17e/ (one checkpoint per run); summaries in data/.
Measures (lasting, establishment, classification bars) are rung 17d's functions, imported unedited.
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

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import model as MM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17e_moved_benefit import moved_run as MR

HERE = Path(__file__).resolve().parent
LAD = HERE.parent
REPO = HERE.parents[4]
RAW = Path.home() / "simulation_results" / "ir_rung17e"
DATA = HERE / "data"
WORKERS = 30

P1_SEEDS = tuple(range(6000, 6100))
P1_ARMS = ("T", "X")
P2_ARMS = {"R": False, "M": True}          # arm -> moved; both run with reputations intact (model arm T)
P2_N = 100
P2_SEED0 = 4000
P1_STATES = 600_000
P2_STATES = 200_000
BLOCK = MR.BLOCK
P1_SEG_END = {"seg2": 15, "seg3": 30}
P2_BLOCKS = P2_STATES // BLOCK
MIX_SEEDS = tuple(range(8000, 8020))
PURE_C_SEEDS = tuple(range(8020, 8030))
PURE_D_SEEDS = tuple(range(8030, 8040))
BOOT = 10_000
FLOOR = 0.5
FAIL_MAX, PASS_MIN, X_NEVER_MIN, REF_MIN, EXT_MAX = 20, 80, 90, 90, 5
GAIN_BOUND = 15.0
UNPAID_MAX = 0.01
C2_GAP, C2_CONTRA, C2_P = 20, 5, 0.01
X_CENSUS_MIN = 90
X_WIN = (200_000, 300_000)                 # census windows (lo, hi]
T_WIN = (200_000, 300_000)
M_WIN = (100_000, 200_000)
BUDGET_CPU_H = 200.0

INHERITED_COMMIT = "0a96fda"               # rung 17d's verdict
INHERITED = ("level2_lasts/model.py", "level2_lasts/lasts.py", "rung17b_imitation/run.py", "level1/level1.py",
             "rung17c_emergence/emergence.py", "rung17c_emergence/run_emergence.py",
             "rung17d_benefit_threshold/threshold.py", "rung17d_benefit_threshold/run_threshold.py")

assert P1_STATES == MR.E.STATES and P2_STATES == RD.P2_STATES and P2_STATES % BLOCK == 0
assert (RD.FAIL_MAX, RD.PASS_MIN, RD.X_NEVER_MIN) == (FAIL_MAX, PASS_MIN, X_NEVER_MIN)


# ------------------------------------------------------------------ identity

def code_sha():
    files = [LAD / f for f in INHERITED] + [HERE / "model.py", HERE / "moved_run.py", HERE / "run_moved.py"]
    return hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:16]


def check_inherited():
    rel = LAD.relative_to(REPO)
    for f in INHERITED:
        old = subprocess.run(["git", "-C", str(REPO), "show", f"{INHERITED_COMMIT}:{rel / f}"], capture_output=True,
                             check=True).stdout
        if old != (LAD / f).read_bytes():
            raise RuntimeError(f"{f} differs from commit {INHERITED_COMMIT}")


def git_commit():
    return subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def _save_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, default=lambda o: o.item() if hasattr(o, "item") else str(o), indent=1))
    os.replace(tmp, path)


def _load(name):
    d = json.loads((DATA / name).read_text())
    if d["code_sha"] != code_sha():
        raise RuntimeError(f"{name} from other code or settings")
    return d


def user_stopped():
    return (DATA / "user_stop.json").exists()


# ------------------------------------------------------------------ runs

def ckpt_path(part, arm, key):
    return RAW / (f"p1_{arm}_{key}.npz" if part == 1 else f"p2_{arm}_{key}.npz")


def _p2_start(i):
    src = RE.load_run("T", RD.p2_sources()[i], must_exist=True)
    if src["next_block"] != MR.E.N_BLOCKS or src["state"] is None or src["extinct_at"] >= 0:
        raise RuntimeError("rung-17c source run not at its end")
    return MR.continuation(src["state"], P2_STATES)


def load_run(part, arm, key, must_exist=False):
    p = ckpt_path(part, arm, key)
    if not p.exists():
        if must_exist:
            raise RuntimeError(f"{p.name}: checkpoint missing")
        run = MR.new_run(P1_STATES) if part == 1 else _p2_start(key)
        run["mv"] = np.zeros(MM.NMV)
        return run
    d = np.load(p)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{p.name}: other code")
    run = MR.from_arrays(d)
    run["mv"] = np.array(d["mv"], np.float64)
    return run


def save_run(part, arm, key, run):
    p = ckpt_path(part, arm, key)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, code_sha=code_sha(), mv=run["mv"], **MR.to_arrays(run))
    os.replace(tmp, p)


def _moved(part, arm):
    return True if part == 1 else P2_ARMS[arm]


def _job(part, arm, key, upto, must_exist):
    run = load_run(part, arm, key, must_exist)
    seed = key if part == 1 else P2_SEED0 + key
    states = P1_STATES if part == 1 else P2_STATES
    model_arm = arm if part == 1 else "T"
    while run["next_block"] < upto and run["extinct_at"] < 0:
        if user_stopped():
            break
        run = MR.run_block(model_arm, seed, run, _moved(part, arm), states=states)
        save_run(part, arm, key, run)
    return f"p{part} {arm} {key} block {run['next_block']}" + (
        f" extinct {run['extinct_at']}" if run["extinct_at"] >= 0 else "")


def _pool(fn, todo):
    todo = list(todo)
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(fn, *a) for a in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for f in done:
                print("finished", f.result(), flush=True)       # a failure raises here: no new submissions
                if nxt < len(todo):
                    live.add(ex.submit(fn, *todo[nxt]))
                    nxt += 1


def p1_jobs():
    return [(1, arm, s) for s in P1_SEEDS for arm in P1_ARMS]


def p2_jobs():
    return [(2, arm, i) for arm in ("R", "M") for i in range(P2_N)]


def _done(jobs, upto):
    for part, arm, key in jobs:
        p = ckpt_path(part, arm, key)
        if not p.exists():
            return False
        d = np.load(p)
        if str(d["code_sha"]) != code_sha():
            raise RuntimeError(f"{p.name}: other code")
        if int(d["next_block"]) < upto and int(d["extinct_at"]) < 0:
            return False
    return True


def p1_done(seg):
    return _done(p1_jobs(), P1_SEG_END[seg])


def p2_done():
    return _done(p2_jobs(), P2_BLOCKS)


def run_jobs(jobs):
    if user_stopped():
        raise RuntimeError("stopped by the user")
    _pool(_job, jobs)
    if user_stopped():
        raise RuntimeError("stopped by the user")


# ------------------------------------------------------------------ measures

def census(run, win):
    """Mean population over the saved rows (every 100th state, rung 17d's population measure) of window (lo, hi] in which
    the run is alive; None if it died before the window starts."""
    lo, hi = win
    ext = run["extinct_at"]
    if ext >= 0 and ext <= lo:
        return None
    rows = np.asarray(run["rows"])
    if not len(rows):
        return None
    m = (rows[:, 0] > lo) & (rows[:, 0] <= hi) & (rows[:, 9] > 0)
    if ext >= 0:
        m &= rows[:, 0] < ext
    return float(rows[m, 9].mean()) if m.any() else None


def unpaid_share(runs):
    due = sum(float(r["mv"][0]) for r in runs)
    return 0.0 if due == 0.0 else sum(float(r["mv"][1]) for r in runs) / due


def boot_diff(a, b, seed):
    """Percentile 95% interval of mean(a) - mean(b), each resampled within itself (unpaired)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    d = np.array([a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean()
                  for _ in range(BOOT)])
    return float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))


def sign_test(r_only, m_only):
    """Exact one-sided p: P(X >= r_only), X ~ Binomial(r_only + m_only, 1/2)."""
    n = r_only + m_only
    if n == 0:
        return 1.0
    return sum(math.comb(n, k) for k in range(r_only, n + 1)) / 2 ** n


def gain_rule(arm_census, x_census, n_x_alive, seed):
    """The population rule against X (PREREGISTRATION.md, Part B section)."""
    a = [v for v in arm_census if v is not None]
    x = [v for v in x_census if v is not None]
    if n_x_alive < X_CENSUS_MIN or not a or not x:
        return dict(reading="no comparison", interval=None)
    lo, hi = boot_diff(a, x, seed)
    return dict(reading="no gain above about 15" if hi <= GAIN_BOUND else "gain not ruled out", interval=(lo, hi),
                n_arm=len(a), n_x=len(x))


def verdict_c1(invalid, user_stop, budget_stop, finished, cls):
    if invalid:
        return "invalid"
    if user_stop and not finished:
        return "incomplete, no verdict"
    if budget_stop:
        return "inconclusive"
    return {"fails to arise": "supported", "arises": "contradicted"}.get(cls, "undecided")


def verdict_c2(invalid, user_stop, finished, r_lasts, m_lasts, p):
    if invalid:
        return "invalid"
    if user_stop and not finished:
        return "incomplete, no verdict"
    gap = r_lasts - m_lasts
    if gap >= C2_GAP and p < C2_P:
        return "supported"
    if gap <= C2_CONTRA:
        return "contradicted"
    return "undecided"


def analyse_partB(d):
    mix = d["mix"]
    C = np.array([r["mean_n"] for r in d["pure"] if r["kind"] == "C"])
    D = np.array([r["mean_n"] for r in d["pure"] if r["kind"] == "D"])
    lo, hi = boot_diff(C, D, 1)
    sh = np.array([r["share"] for r in mix])
    rng = np.random.default_rng(0)
    bm = np.array([sh[rng.integers(0, len(sh), len(sh))].mean() for _ in range(BOOT)])
    allr = mix + d["pure"]
    due = sum(r["due"] for r in allr)
    unpaid = 0.0 if due == 0 else sum(r["unpaid"] for r in allr) / due
    gate = bool(-GAIN_BOUND <= lo and hi <= GAIN_BOUND and unpaid <= UNPAID_MAX)
    return dict(mean_n_all_disc=float(C.mean()), mean_n_all_alld=float(D.mean()), diff_interval=(lo, hi),
                unpaid_share=unpaid, gate_passed=gate, mean_share=float(sh.mean()),
                share_hi=float(np.quantile(bm, 0.975)), within_group_disadvantage=bool(np.quantile(bm, 0.975) < 0.5),
                group_benefit=bool(lo > 0.0), extinct=int(sum(r["extinct"] for r in allr)))


# ------------------------------------------------------------------ stages

def _b_job(kind, seed):
    t0 = time.process_time()
    if kind == "mix":
        r = dict(seed=seed, **MR.run_mixed(seed, True))
    else:
        r = dict(kind=kind, seed=seed, **MR.run_pure(kind, seed, True))
    r["cpu_s"] = time.process_time() - t0
    return r


def stage_partB():
    if (DATA / "partB.json").exists():
        raise RuntimeError("Part B already run")
    todo = [("mix", s) for s in MIX_SEEDS] + [("C", s) for s in PURE_C_SEEDS] + [("D", s) for s in PURE_D_SEEDS]
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(_b_job, *zip(*todo)))
    if user_stopped():
        raise RuntimeError("stopped by the user during Part B: no gate result is written")
    d = dict(mix=[r for r in res if "kind" not in r], pure=[r for r in res if "kind" in r],
             cpu_s=float(sum(r["cpu_s"] for r in res)), code_sha=code_sha(), commit=git_commit())
    d["analysis"] = analyse_partB(d)
    _save_json(DATA / "partB.json", d)
    print(json.dumps(d["analysis"], indent=1))


def gate_passed():
    if not (DATA / "partB.json").exists():
        raise RuntimeError("Part B not run")
    return bool(_load("partB.json")["analysis"]["gate_passed"])


def _p1_runs(upto):
    """upto None: each run to its own end (after a user stop)."""
    S = {}
    for arm in P1_ARMS:
        L_ = []
        for s in P1_SEEDS:
            if upto is None and not ckpt_path(1, arm, s).exists():    # user stop before this run started
                continue
            run = load_run(1, arm, s, must_exist=True)
            u = RD.run_end(run, P1_STATES) if upto is None else upto
            r = RD.p1_summary(run, u)
            r.update(seed=s, census=census(run, X_WIN if arm == "X" else T_WIN), mv=run["mv"].tolist(),
                     alive_at_300k=bool((run["extinct_at"] < 0 or run["extinct_at"] > X_WIN[1])
                                        and run["next_block"] * BLOCK >= X_WIN[1]))
            L_.append(r)
        S[arm] = L_
    return S


def _p2_runs(own_end=False):
    S = {}
    for arm in ("R", "M"):
        L_ = []
        for i in range(P2_N):
            if not ckpt_path(2, arm, i).exists():
                continue
            run = load_run(2, arm, i, must_exist=True)
            r = RD.p2_summary(run, RD.run_end(run, P2_STATES) if own_end else P2_STATES)
            r.update(i=i, seed=P2_SEED0 + i, census=census(run, M_WIN), mv=run["mv"].tolist(),
                     finished=bool(run["extinct_at"] >= 0 or run["next_block"] >= P2_BLOCKS))
            L_.append(r)
        S[arm] = L_
    return S


def budget_rule(S1, S2, extra_s=0.0):
    rest = P1_STATES - P1_SEG_END["seg2"] * BLOCK
    spent = (sum(r["cpu_s"] for v in S1.values() for r in v) + sum(r["cpu_s"] for v in S2.values() for r in v)
             + extra_s)
    proj = sum(rest * r["cpu_s"] / max(1, r["last_state"]) for v in S1.values() for r in v if not r["extinct"])
    total = (spent + proj) / 3600
    return dict(cpu_h_spent=spent / 3600, projected_total_cpu_h=total, budget_stop=bool(total > BUDGET_CPU_H))


def stage_budget():
    if (DATA / "budget.json").exists():
        raise RuntimeError("budget check already made: it is not repeated")
    res = budget_rule(_p1_runs(P1_SEG_END["seg2"] * BLOCK), _p2_runs(), _load("partB.json")["cpu_s"])
    res.update(state=P1_SEG_END["seg2"] * BLOCK, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "budget.json", res)
    print(json.dumps(res, indent=1))


def budget_continue():
    return not _load("budget.json")["budget_stop"]


def _times(xs):
    xs = sorted(x for x in xs if x is not None)
    q = (lambda p: float(np.quantile(xs, p))) if xs else (lambda p: None)
    return dict(n=len(xs), q25=q(0.25), median=q(0.5), q75=q(0.75))


def analyse(S1, S2, pb, user_stop, budget_stop, p1_finished, p2_finished):
    """Verdicts from run summaries (PREREGISTRATION.md, 'Registered outcomes'). Pure function of its inputs (tests)."""
    if pb is None:                                          # stopped by the user before Part B finished
        return dict(C1="incomplete, no verdict", C2="incomplete, no verdict", part1={}, part2={}, partB=None,
                    gate_passed=None)
    gate_ok = bool(pb["gate_passed"])
    # Part 2
    R, M = {r["i"]: r for r in S2.get("R", [])}, {r["i"]: r for r in S2.get("M", [])}
    r_l, m_l = sum(r["lasts"] for r in R.values()), sum(r["lasts"] for r in M.values())
    r_only = sum(1 for i in R if R[i]["lasts"] and i in M and not M[i]["lasts"])
    m_only = sum(1 for i in M if M[i]["lasts"] and i in R and not R[i]["lasts"])
    p = sign_test(r_only, m_only)
    r_failed_known = sum(1 for r in R.values() if r["extinct"] or r["first_fall"] is not None
                         or (r.get("finished", False) and not r["lasts"]))
    ext_R, ext_M = sum(r["extinct"] for r in R.values()), sum(r["extinct"] for r in M.values())
    unpaid_M = unpaid_share([dict(mv=r["mv"]) for r in M.values()])
    r_breach = (r_l < REF_MIN) if p2_finished else (r_failed_known > P2_N - REF_MIN)   # 90 can no longer be reached
    p2_invalid = (not gate_ok) or r_breach or ext_R > EXT_MAX or ext_M > EXT_MAX or unpaid_M > UNPAID_MAX
    c2 = verdict_c2(p2_invalid, user_stop, p2_finished, r_l, m_l, p)
    # Part 1
    T, X = S1.get("T", []), S1.get("X", [])
    est_T = sum(r["established"] for r in T)
    never_X = sum(not r["established"] for r in X)
    ext_T, ext_X = sum(r["extinct"] for r in T), sum(r["extinct"] for r in X)
    unpaid_T, unpaid_X = unpaid_share(T), unpaid_share(X)
    p1_invalid = (not gate_ok) or ext_T > EXT_MAX or ext_X > EXT_MAX or unpaid_T > UNPAID_MAX or unpaid_X > UNPAID_MAX
    cls1 = RD.classify_p1(est_T, never_X) if p1_finished else "not classified (incomplete)"
    c1 = verdict_c1(p1_invalid, user_stop, budget_stop, p1_finished, cls1)
    # the population rule against X
    n_x_alive = sum(r["alive_at_300k"] for r in X)
    xc = [r["census"] for r in X]
    gain_T = gain_rule([r["census"] for r in T], xc, n_x_alive, 2)
    gain_M = gain_rule([r["census"] for r in M.values()], xc, n_x_alive, 3)
    part1 = dict(established_T=est_T, established_T_ci=RD.wilson(est_T, len(T)), never_established_X=never_X,
                 classification=cls1, extinct_T=ext_T, extinct_X=ext_X, unpaid_T=unpaid_T, unpaid_X=unpaid_X,
                 holds_T=sum(RE.holds(r) for r in T) if p1_finished else None,
                 first_rise_T=_times([r["s_rise"] for r in T]), s_E_T=_times([r["s_E"] for r in T]),
                 max_w_T=max([(r["max_w"] or 0) for r in T], default=None),
                 max_w_X=max([(r["max_w"] or 0) for r in X], default=None),
                 census_T=_times([r["census"] for r in T]), census_X=_times(xc), x_alive_at_300k=n_x_alive,
                 census_left_out_T=sum(r["census"] is None for r in T),
                 census_left_out_X=sum(r["census"] is None for r in X),
                 gain_rule_T=gain_T, invalid=p1_invalid)
    part2 = dict(lasts_R=r_l, lasts_M=m_l, gap=r_l - m_l, r_only=r_only, m_only=m_only, sign_test_p=p,
                 classification_M=RD.classify_p2(m_l) if p2_finished else "not classified (incomplete)",
                 extinct_R=ext_R, extinct_M=ext_M, unpaid_M=unpaid_M, r_failed_known=r_failed_known,
                 first_fall_M=_times([r["first_fall"] for r in M.values()]),
                 first_fall_R=_times([r["first_fall"] for r in R.values()]),
                 recovered_after_fall_M=sum(r["recovered_after_fall"] for r in M.values()),
                 n_mean_R=float(np.mean([r["n_mean"] for r in R.values()])) if R else None,
                 n_mean_M=float(np.mean([r["n_mean"] for r in M.values()])) if M else None,
                 paid_hi_M=sum(r["mv"][2] for r in M.values()), paid_lo_M=sum(r["mv"][3] for r in M.values()),
                 charged_acts_M=sum(r["mv"][4] for r in M.values()),
                 census_M=_times([r["census"] for r in M.values()]),
                 census_left_out_M=sum(r["census"] is None for r in M.values()), gain_rule_M=gain_M,
                 invalid=p2_invalid)
    return dict(C1=c1, C2=c2, part1=part1, part2=part2, partB=pb, gate_passed=gate_ok)


def stage_analyse():
    user_stop = user_stopped()
    pbd = _load("partB.json") if (DATA / "partB.json").exists() else None
    pb = pbd["analysis"] if pbd else None
    if pb is None and not user_stop:
        raise RuntimeError("analysis before Part B")
    budget = _load("budget.json") if (DATA / "budget.json").exists() else dict(budget_stop=False)
    p2_fin = p2_done()
    p1_fin = (not budget["budget_stop"]) and p1_done("seg3")
    if not user_stop and pb is not None and pb["gate_passed"] and not (p2_fin and (p1_fin or budget["budget_stop"])):
        raise RuntimeError("analysis before the run is complete")
    if pb is not None and pb["gate_passed"]:
        p1_upto = P1_STATES if p1_fin else (None if user_stop else P1_SEG_END["seg2"] * BLOCK)
        S1 = _p1_runs(p1_upto)
        S2 = _p2_runs(own_end=user_stop)
    else:
        S1, S2 = {}, {}
    out = analyse(S1, S2, pb, user_stop, budget["budget_stop"], p1_fin, p2_fin)
    cpu = (sum(r["cpu_s"] for v in S1.values() for r in v) + sum(r["cpu_s"] for v in S2.values() for r in v)
           + (pbd["cpu_s"] if pbd else 0.0))
    out.update(budget=budget, user_stop=user_stop, cpu_h=cpu / 3600, p2_sources=RD.p2_sources(), runs1=S1, runs2=S2,
               code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print("C1:", out["C1"], " C2:", out["C2"])
    print(json.dumps({k: out[k] for k in ("part1", "part2", "partB")}, indent=1))


def main(stage):
    check_inherited()
    if stage != "analyse" and user_stopped():
        raise SystemExit("stopped by the user (data/user_stop.json): only analyse may run")
    if stage == "partB":
        stage_partB()
    elif stage == "seg2":
        if not gate_passed():
            print("Part B gate failed: the test is invalid; nothing more is run")
            return
        run_jobs([j + (P2_BLOCKS, False) for j in p2_jobs()] + [j + (P1_SEG_END["seg2"], False) for j in p1_jobs()])
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 incomplete")
    elif stage == "budget":
        if not gate_passed():
            return
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        stage_budget()
    elif stage == "seg3":
        if not gate_passed():
            return
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        if not budget_continue():
            print("budget check stopped Part 1: seg3 not run")
            return
        run_jobs([j + (P1_SEG_END["seg3"], True) for j in p1_jobs()])
        if not p1_done("seg3"):
            raise RuntimeError("seg3 incomplete")
    elif stage == "analyse":
        stage_analyse()
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main(sys.argv[1])
