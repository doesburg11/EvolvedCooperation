"""Runner and analysis of rung 17f (PREREGISTRATION.md in this folder): rung 17e's design at four charge shares.

From the repo root, per stage (each refuses to start before the stages it follows are complete):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge.run_charge <stage>

Stages, in order:
  partB    per share: pure worlds (gain to the population) and mixed shuffled worlds (within-group disadvantage)
  seg2     Part 2 (arm M at each share, 200,000 states) and Part 1 (T and X at each share) to state 300,000, one queue,
           Part 2 first
  look     the first look at about 10% (read only; writes data/first_look.json; informs the user, decides nothing)
  budget   budget check (stop Part 1 if the projected total exceeds BUDGET_CPU_H); made once
  seg3     Part 1 to state 600,000, unless the budget check stopped it
  analyse  per-share classifications, the GO rule, verdicts
A user stop is recorded by writing data/user_stop.json; runs then halt at their next block boundary.
Raw output: ~/simulation_results/ir_rung17f/; summaries in data/. Measures are rung 17d's functions, imported unedited.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import model as MM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17f_partial_charge import charge_run as CR

HERE = Path(__file__).resolve().parent
LAD = HERE.parent
REPO = HERE.parents[4]
RAW = Path.home() / "simulation_results" / "ir_rung17f"
DATA = HERE / "data"
WORKERS = 30

SHARES = (0.8, 0.7, 0.6, 0.5)
GO_SHARES = (0.8, 0.7, 0.6)                # calibrated gain at most about +50% (calib_gain.json: +16, +30, +51%)
T_SEEDS = tuple(range(6000, 6100))
X_SEEDS = tuple(range(6000, 6050))
P2_N = 100
P2_SEED0 = 4000
P1_STATES = 600_000
P2_STATES = 200_000
BLOCK = CR.BLOCK
P1_SEG_END = {"seg2": 15, "seg3": 30}
P2_BLOCKS = P2_STATES // BLOCK
MIX_SEEDS = tuple(range(8000, 8020))
PURE_C_SEEDS = tuple(range(8020, 8030))
PURE_D_SEEDS = tuple(range(8030, 8040))
BOOT = 10_000
FAIL_MAX, PASS_MIN = 20, 80                # rung 17d's classification bars (of 100)
X_NEVER_MIN = 45                           # of 50 X runs (90%, rung 17d's 90 of 100)
MOST_MIN = 51                              # GO: established in most T runs (at least 51 of 100)
EXT_MAX = 5                                # died out, per arm and share (of 100; X: of 50, same count)
UNPAID_MAX = 0.01
T_WIN = (200_000, 300_000)                 # census windows (lo, hi]
M_WIN = (100_000, 200_000)
BUDGET_CPU_H = 400.0
LOOK_CPU_H = 19.0                          # first look: about 10% of the expected 190 CPU-hours

INHERITED_COMMIT = "64c578e"               # rung 17e's verdict
INHERITED = ("level2_lasts/model.py", "level2_lasts/lasts.py", "rung17b_imitation/run.py", "level1/level1.py",
             "rung17c_emergence/emergence.py", "rung17c_emergence/run_emergence.py",
             "rung17d_benefit_threshold/threshold.py", "rung17d_benefit_threshold/run_threshold.py",
             "rung17e_moved_benefit/model.py", "rung17e_moved_benefit/moved_run.py")

assert P1_STATES == CR.E.STATES and P2_STATES == RD.P2_STATES and P2_STATES % BLOCK == 0
assert (RD.FAIL_MAX, RD.PASS_MIN) == (FAIL_MAX, PASS_MIN)
assert set(GO_SHARES) <= set(SHARES)


# ------------------------------------------------------------------ identity

def code_sha():
    files = [LAD / f for f in INHERITED] + [HERE / "model.py", HERE / "charge_run.py", HERE / "run_charge.py"]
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

def _fs(f):
    return f"f{int(round(f * 100)):03d}"


def ckpt_path(part, f, arm, key):
    return RAW / f"p{part}_{_fs(f)}_{arm}_{key}.npz"


def _p2_start(i):
    src = RE.load_run("T", RD.p2_sources()[i], must_exist=True)
    if src["next_block"] != CR.E.N_BLOCKS or src["state"] is None or src["extinct_at"] >= 0:
        raise RuntimeError("rung-17c source run not at its end")
    return CR.continuation(src["state"], P2_STATES)


def load_run(part, f, arm, key, must_exist=False):
    p = ckpt_path(part, f, arm, key)
    if not p.exists():
        if must_exist:
            raise RuntimeError(f"{p.name}: checkpoint missing")
        run = CR.new_run(P1_STATES) if part == 1 else _p2_start(key)
        run["mv"] = np.zeros(MM.NMV)
        return run
    d = np.load(p)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{p.name}: other code")
    run = CR.from_arrays(d)
    run["mv"] = np.array(d["mv"], np.float64)
    return run


def save_run(part, f, arm, key, run):
    p = ckpt_path(part, f, arm, key)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, code_sha=code_sha(), mv=run["mv"], **CR.to_arrays(run))
    os.replace(tmp, p)


def _job(part, f, arm, key, upto, must_exist):
    run = load_run(part, f, arm, key, must_exist)
    seed = key if part == 1 else P2_SEED0 + key
    states = P1_STATES if part == 1 else P2_STATES
    model_arm = arm if part == 1 else "T"
    while run["next_block"] < upto and run["extinct_at"] < 0:
        if user_stopped():
            break
        run = CR.run_block(model_arm, seed, run, True, f, states=states)
        save_run(part, f, arm, key, run)
    return f"p{part} {_fs(f)} {arm} {key} block {run['next_block']}" + (
        f" extinct {run['extinct_at']}" if run["extinct_at"] >= 0 else "")


def _pool(fn, todo):
    todo = list(todo)
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(fn, *a) for a in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for fu in done:
                print("finished", fu.result(), flush=True)      # a failure raises here: no new submissions
                if nxt < len(todo):
                    live.add(ex.submit(fn, *todo[nxt]))
                    nxt += 1


def p1_jobs():
    """Interleaved by seed so that every share and arm advances together."""
    jobs = []
    for s in T_SEEDS:
        for f in SHARES:
            jobs.append((1, f, "T", s))
            if s in X_SEEDS:
                jobs.append((1, f, "X", s))
    return jobs


def p2_jobs():
    return [(2, f, "M", i) for i in range(P2_N) for f in SHARES]


def _done(jobs, upto):
    for part, f, arm, key in jobs:
        p = ckpt_path(part, f, arm, key)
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
    """Mean population over the saved rows (every 100th state) of window (lo, hi] while the run is alive; None if it
    died before the window starts or has no rows there."""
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


def unpaid_share(mvs):
    due = sum(float(m[0]) for m in mvs)
    return 0.0 if due == 0.0 else sum(float(m[1]) for m in mvs) / due


def boot_diff(a, b, seed):
    a, b = np.asarray(a, float), np.asarray(b, float)
    rng = np.random.default_rng(seed)
    d = np.array([a[rng.integers(0, len(a), len(a))].mean() - b[rng.integers(0, len(b), len(b))].mean()
                  for _ in range(BOOT)])
    return float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))


def classify_p1(est_T, never_X):
    if est_T <= FAIL_MAX:
        return "fails to arise"
    if est_T >= PASS_MIN and never_X >= X_NEVER_MIN:
        return "arises"
    return "undecided"


def share_result(p1T, p1X, p2M, pb_share, p1_finished, p2_finished, budget_stop, user_stop):
    """Per-share outcome (PREREGISTRATION.md, 'Registered outcomes'). Pure function of its inputs (tests).
    p1T, p1X, p2M: lists of run summaries (p1: established, extinct, mv; p2: lasts, extinct, mv)."""
    est_T = sum(r["established"] for r in p1T)
    never_X = sum(not r["established"] for r in p1X)
    lasts_M = sum(r["lasts"] for r in p2M)
    ext = dict(T=sum(r["extinct"] for r in p1T), X=sum(r["extinct"] for r in p1X), M=sum(r["extinct"] for r in p2M))
    unp = dict(T=unpaid_share([r["mv"] for r in p1T]), X=unpaid_share([r["mv"] for r in p1X]),
               M=unpaid_share([r["mv"] for r in p2M]))
    pb_bad = pb_share is None or pb_share["unpaid_share"] > UNPAID_MAX
    p1_invalid = pb_bad or ext["T"] > EXT_MAX or ext["X"] > EXT_MAX or unp["T"] > UNPAID_MAX or unp["X"] > UNPAID_MAX
    p2_invalid = pb_bad or ext["M"] > EXT_MAX or unp["M"] > UNPAID_MAX
    if p1_invalid:
        p1 = "invalid"
    elif user_stop and not p1_finished:
        p1 = "incomplete"
    elif budget_stop or not p1_finished:
        p1 = "inconclusive"
    else:
        p1 = classify_p1(est_T, never_X)
    if p2_invalid:
        p2 = "invalid"
    elif not p2_finished:
        p2 = "incomplete" if user_stop else "inconclusive"
    else:
        p2 = RD.classify_p2(lasts_M)
    complete = p1 not in ("invalid", "incomplete", "inconclusive") and p2 not in ("invalid", "incomplete",
                                                                                   "inconclusive")
    go = bool(complete and est_T >= MOST_MIN and never_X >= X_NEVER_MIN and lasts_M >= PASS_MIN)
    return dict(established_T=est_T, n_T=len(p1T), never_X=never_X, n_X=len(p1X), lasts_M=lasts_M, n_M=len(p2M),
                part1=p1, part2=p2, extinct=ext, unpaid=unp, complete=complete, go=go)


def go_verdict(per_share):
    """GO if some GO share has go True; NO-GO if every GO share is complete and none has go; otherwise
    inconclusive (some GO share invalid, incomplete or inconclusive and none passed)."""
    rs = [per_share[_fs(f)] for f in GO_SHARES]
    if any(r["go"] for r in rs):
        return "GO"
    if all(r["complete"] for r in rs):
        return "NO-GO"
    return "inconclusive"


def analyse_partB_share(d, D):
    """d: Part B results of one share (mix, pure C); D: pure-defector means (shared by all shares)."""
    C = np.array([r["mean_n"] for r in d["pure"]])
    lo, hi = boot_diff(C, D, 1)
    sh = np.array([r["share"] for r in d["mix"]])
    rng = np.random.default_rng(0)
    bm = np.array([sh[rng.integers(0, len(sh), len(sh))].mean() for _ in range(BOOT)])
    allr = d["mix"] + d["pure"]
    due = sum(r["due"] for r in allr)
    unpaid = 0.0 if due == 0 else sum(r["unpaid"] for r in allr) / due
    return dict(mean_n_all_disc=float(C.mean()), mean_n_all_alld=float(np.mean(D)), gain=float(C.mean() - np.mean(D)),
                gain_pct=float(100 * (C.mean() - np.mean(D)) / np.mean(D)), gain_interval=(lo, hi),
                unpaid_share=unpaid, mean_share=float(sh.mean()), share_hi=float(np.quantile(bm, 0.975)),
                within_group_disadvantage=bool(np.quantile(bm, 0.975) < 0.5), group_benefit=bool(lo > 0.0),
                extinct=int(sum(r["extinct"] for r in allr)))


# ------------------------------------------------------------------ stages

def _b_job(kind, seed, f):
    t0 = time.process_time()
    if kind == "mix":
        r = dict(seed=seed, cfrac=f, **CR.run_mixed(seed, True, f))
    else:
        r = dict(kind=kind, seed=seed, cfrac=f, **CR.run_pure(kind, seed, True, f))
    r["cpu_s"] = time.process_time() - t0
    return r


def stage_partB():
    if (DATA / "partB.json").exists():
        raise RuntimeError("Part B already run")
    todo = ([("mix", s, f) for f in SHARES for s in MIX_SEEDS] + [("C", s, f) for f in SHARES for s in PURE_C_SEEDS]
            + [("D", s, 1.0) for s in PURE_D_SEEDS])
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(_b_job, *zip(*todo)))
    if user_stopped():
        raise RuntimeError("stopped by the user during Part B: nothing is written")
    D = np.array([r["mean_n"] for r in res if r.get("kind") == "D"])
    per = {}
    for f in SHARES:
        d = dict(mix=[r for r in res if "kind" not in r and r["cfrac"] == f],
                 pure=[r for r in res if r.get("kind") == "C" and r["cfrac"] == f])
        per[_fs(f)] = dict(runs=d, analysis=analyse_partB_share(d, D))
    out = dict(per_share=per, pure_D=[r for r in res if r.get("kind") == "D"],
               cpu_s=float(sum(r["cpu_s"] for r in res)), code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "partB.json", out)
    print(json.dumps({k: v["analysis"] for k, v in per.items()}, indent=1))


def _p1_runs(f, arm, upto):
    """upto None: each run to its own end (after a user stop); runs without a checkpoint are skipped."""
    L_ = []
    for s in (T_SEEDS if arm == "T" else X_SEEDS):
        if not ckpt_path(1, f, arm, s).exists():
            if upto is None:
                continue
            raise RuntimeError(f"p1 {_fs(f)} {arm} {s}: checkpoint missing")
        run = load_run(1, f, arm, s, must_exist=True)
        u = RD.run_end(run, P1_STATES) if upto is None else upto
        r = RD.p1_summary(run, u)
        r.update(seed=s, census=census(run, T_WIN), mv=run["mv"].tolist())
        L_.append(r)
    return L_


def _p2_runs(f, own_end=False):
    L_ = []
    for i in range(P2_N):
        if not ckpt_path(2, f, "M", i).exists():
            if own_end:
                continue
            raise RuntimeError(f"p2 {_fs(f)} M {i}: checkpoint missing")
        run = load_run(2, f, "M", i, must_exist=True)
        r = RD.p2_summary(run, RD.run_end(run, P2_STATES) if own_end else P2_STATES)
        r.update(i=i, seed=P2_SEED0 + i, census=census(run, M_WIN), mv=run["mv"].tolist())
        L_.append(r)
    return L_


def stage_look():
    """First look at about 10% (read only). Counts, per share, Part 2 runs that fell below 0.5 so far and Part 1 runs
    established so far, from whatever checkpoints exist, and the CPU time spent so far (the look is registered at about
    10% of the expected 190 CPU-hours; LOOK_CPU_H)."""
    out = {}
    spent = 0.0
    for f in SHARES:
        p2 = []
        for i in range(P2_N):
            p = ckpt_path(2, f, "M", i)
            if p.exists():
                run = load_run(2, f, "M", i, must_exist=True)
                spent += run["cpu_s"]
                p2.append(RD.p2_summary(run, RD.run_end(run, P2_STATES)))
        p1 = {}
        for arm in ("T", "X"):
            L_ = []
            for s in (T_SEEDS if arm == "T" else X_SEEDS):
                p = ckpt_path(1, f, arm, s)
                if p.exists():
                    run = load_run(1, f, arm, s, must_exist=True)
                    spent += run["cpu_s"]
                    L_.append(RD.p1_summary(run, RD.run_end(run, P1_STATES)))
            p1[arm] = L_
        out[_fs(f)] = dict(p2_started=len(p2), p2_fallen=sum(r["first_fall"] is not None for r in p2),
                           p2_states=[r["last_state"] for r in p2],
                           p1_T_started=len(p1["T"]), p1_T_established=sum(r["established"] for r in p1["T"]),
                           p1_X_started=len(p1["X"]), p1_X_established=sum(r["established"] for r in p1["X"]))
    out.update(time=time.strftime("%Y-%m-%d %H:%M"), cpu_h_spent=spent / 3600, cpu_h_registered_look=LOOK_CPU_H,
               code_sha=code_sha())
    _save_json(DATA / "first_look.json", out)
    print(f"CPU-hours spent in checkpoints: {spent / 3600:.1f} (look registered at about {LOOK_CPU_H})")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "p2_states"} for k, v in out.items()
                      if k.startswith("f")}, indent=1))


def budget_rule(S1, S2, extra_s=0.0):
    rest = P1_STATES - P1_SEG_END["seg2"] * BLOCK
    spent = sum(r["cpu_s"] for v in S1 for r in v) + sum(r["cpu_s"] for v in S2 for r in v) + extra_s
    proj = sum(rest * r["cpu_s"] / max(1, r["last_state"]) for v in S1 for r in v if not r["extinct"])
    total = (spent + proj) / 3600
    return dict(cpu_h_spent=spent / 3600, projected_total_cpu_h=total, budget_stop=bool(total > BUDGET_CPU_H))


def stage_budget():
    if (DATA / "budget.json").exists():
        raise RuntimeError("budget check already made: it is not repeated")
    upto = P1_SEG_END["seg2"] * BLOCK
    S1 = [_p1_runs(f, arm, upto) for f in SHARES for arm in ("T", "X")]
    S2 = [_p2_runs(f) for f in SHARES]
    res = budget_rule(S1, S2, _load("partB.json")["cpu_s"])
    res.update(state=upto, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "budget.json", res)
    print(json.dumps(res, indent=1))


def stage_analyse():
    user_stop = user_stopped()
    pbd = _load("partB.json") if (DATA / "partB.json").exists() else None
    if pbd is None and not user_stop:
        raise RuntimeError("analysis before Part B")
    budget = _load("budget.json") if (DATA / "budget.json").exists() else dict(budget_stop=False)
    p2_fin = p2_done()
    p1_fin = (not budget["budget_stop"]) and p1_done("seg3")
    if not user_stop and not (p2_fin and (p1_fin or budget["budget_stop"])):
        raise RuntimeError("analysis before the run is complete")
    per, runs, cpu = {}, {}, (pbd["cpu_s"] if pbd else 0.0)
    for f in SHARES:
        k = _fs(f)
        if pbd is None:
            T, X, M = [], [], []
        else:
            p1_upto = P1_STATES if p1_fin else (None if user_stop else P1_SEG_END["seg2"] * BLOCK)
            T, X = _p1_runs(f, "T", p1_upto), _p1_runs(f, "X", p1_upto)
            M = _p2_runs(f, own_end=user_stop)
        pbs = pbd["per_share"][k]["analysis"] if pbd else None
        r = share_result(T, X, M, pbs, p1_fin, p2_fin, budget["budget_stop"], user_stop)
        cT = [x["census"] for x in T if x["census"] is not None]
        cX = [x["census"] for x in X if x["census"] is not None]
        cM = [x["census"] for x in M if x["census"] is not None]
        r.update(partB=pbs, census_T=float(np.mean(cT)) if cT else None, census_X=float(np.mean(cX)) if cX else None,
                 census_M=float(np.mean(cM)) if cM else None,
                 holds_T=sum(bool(RE.holds(x)) for x in T) if p1_fin else None,
                 first_fall_M=[x["first_fall"] for x in M if x["first_fall"] is not None],
                 paid_hi_M=sum(x["mv"][2] for x in M), paid_lo_M=sum(x["mv"][3] for x in M))
        per[k] = r
        runs[k] = dict(T=T, X=X, M=M)
        cpu += sum(x["cpu_s"] for x in T + X + M)
    out = dict(GO=go_verdict(per), per_share=per, budget=budget, user_stop=user_stop, cpu_h=cpu / 3600,
               p2_sources=RD.p2_sources(), runs=runs, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print("GO rule:", out["GO"])
    for k, r in per.items():
        print(k, {kk: r[kk] for kk in ("established_T", "never_X", "lasts_M", "part1", "part2", "go")})


def main(stage):
    check_inherited()
    if stage not in ("analyse", "look") and user_stopped():
        raise SystemExit("stopped by the user (data/user_stop.json): only analyse may run")
    if stage == "partB":
        stage_partB()
    elif stage == "seg2":
        _load("partB.json")
        run_jobs([j + (P2_BLOCKS, False) for j in p2_jobs()] + [j + (P1_SEG_END["seg2"], False) for j in p1_jobs()])
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 incomplete")
    elif stage == "look":
        stage_look()
    elif stage == "budget":
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        stage_budget()
    elif stage == "seg3":
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        if _load("budget.json")["budget_stop"]:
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
