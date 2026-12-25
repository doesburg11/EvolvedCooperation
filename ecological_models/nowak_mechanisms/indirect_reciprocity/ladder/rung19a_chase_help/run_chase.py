"""Runner and analysis of rung 19a (PREREGISTRATION.md in this folder): rung 17c's runner (copied) with this folder's
model copy and chase rule, at the registered chase settings (SETTINGS), 100 runs per arm, bars scaled to 100 runs.

From the repo root, per stage (each refuses to start before the stages it follows are complete):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help.run_chase <stage>

Stages, in order:
  seg1      blocks 0-2 of every run (to state 60,000)
  look      first look at state 60,000 (informs the user; no kill rule)
  seg2      blocks 3-14 (to state 300,000)
  interim   futility (T), control (X) and budget checks at state 300,000
  seg3      blocks 15-29 (to state 600,000), only if the interim did not stop the run
  analyse   registered criteria (E1-E3) and the verdict
A user stop is recorded by writing data/user_stop.json ({"note": ...}); the analysis then reports "incomplete".
Raw output: ~/simulation_results/ir_rung19a/ (one checkpoint per run); summaries in data/.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from pathlib import Path

import numpy as np
from scipy.stats import fisher_exact

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.level1 import level1 as V
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import emergence as E
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR

HERE = Path(__file__).resolve().parent
LAD = HERE.parent
REPO = HERE.parents[4]
RAW = Path.home() / "simulation_results" / "ir_rung19a"
DATA = HERE / "data"
WORKERS = 30

K = 10
SETTINGS = {"A": (0.1, 0.8, 0.5)}         # name -> (p1, p2, beta); prey value pv = beta / (k p1)
ARMS = tuple(f"{m}{s}" for s in SETTINGS for m in ("T", "X"))   # TA, XA, ...: standing intact (T) or shuffled (X)
SEEDS = tuple(range(10_000, 10_100))      # 100 runs per arm; all arms share seeds (new: rung 17c used 2000-2199)


def ch_of(arm):
    p1, p2, be = SETTINGS[arm[1:]]
    return (p1, p2, be / (K * p1))
SEG_END = {"seg1": 3, "seg2": 15, "seg3": 30}   # blocks completed after each segment (60k, 300k, 600k states)
FLOOR, EST = 0.5, 0.9
W = 1000                                   # smoothing window of w(s)
EST_BY = 450_000                           # a run must be established by this state to hold
LAST100, LAST5000 = 100, 5000
E1_MIN = 80                                # of 100 T runs hold
E2_MIN = 90                                # of 100 X runs live and end below the floor
E3_P = 0.01
X_EXTINCT_MAX = 0.05                       # more X extinctions: inconclusive
LOOK_STATE, INTERIM_STATE = 60_000, 300_000
FUTILITY_MIN = 55                          # T runs established by 300,000 and above the floor since
X_KILL_MAX = 10                            # X runs with w(300,000) >= floor
EST_CPU_PER_STATE = 6.8 / 1000            # CPU seconds per state of an established run (registered: 6.8 per 1,000)
BUDGET_CPU_H = 350.0

INHERITED_COMMIT = "dcffce4"               # rung 17i's verdict (the files below are unchanged since rung 17c's)
INHERITED = ("level2_lasts/model.py", "level2_lasts/lasts.py", "rung17b_imitation/run.py", "level1/level1.py",
             "rung17c_emergence/emergence.py")


# ------------------------------------------------------------------ identity

def code_sha():
    """The frozen experiment: model, lasts settings, rung-17b runner, level-1 trial code, this rung's code and this
    whole runner (every stage, measure and verdict rule)."""
    files = [LAD / f for f in INHERITED] + [HERE / "model.py", HERE / "chase_run.py", HERE / "run_chase.py"]
    return hashlib.sha256(b"".join(f.read_bytes() for f in files)).hexdigest()[:16]


def check_inherited():
    """The inherited files are byte-identical to their versions at the level-1 test's commit."""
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


# ------------------------------------------------------------------ runs

def ckpt_path(arm, seed):
    return RAW / f"{arm}_{seed}.npz"


def user_stopped():
    return (DATA / "user_stop.json").exists()


def load_run(arm, seed, must_exist=False):
    p = ckpt_path(arm, seed)
    if not p.exists():
        if must_exist:
            raise RuntimeError(f"{p.name}: checkpoint missing")
        run = CR.new_run()
        run["mv"] = np.zeros(CR.M.NMV)
        return run
    d = np.load(p)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{p.name}: other code")
    run = CR.from_arrays(d)
    run["mv"] = np.array(d["mv"], np.float64)
    return run


def save_run(arm, seed, run):
    p = ckpt_path(arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, code_sha=code_sha(), mv=run["mv"], **CR.to_arrays(run))
    os.replace(tmp, p)


def _job(arm, seed, upto, must_exist):
    run = load_run(arm, seed, must_exist)
    while run["next_block"] < upto and run["extinct_at"] < 0:
        if user_stopped():                         # a user stop halts every run at its next block boundary
            break
        run = CR.run_block(arm[0], seed, run, ch_of(arm))
        save_run(arm, seed, run)                   # a checkpoint after every block
    return f"{arm}_{seed} block {run['next_block']}" + (f" extinct {run['extinct_at']}" if run["extinct_at"] >= 0 else "")


def _pool(fn, todo):
    todo = list(todo)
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


def segment_done(seg):
    for arm in ARMS:
        for s in SEEDS:
            p = ckpt_path(arm, s)
            if not p.exists():
                return False
            d = np.load(p)
            if str(d["code_sha"]) != code_sha():
                raise RuntimeError(f"{p.name}: other code")
            if int(d["next_block"]) < SEG_END[seg] and int(d["extinct_at"]) < 0:
                return False
    return True


def run_segment(seg):
    if user_stopped():
        raise RuntimeError("stopped by the user")
    _pool(_job, [(arm, s, SEG_END[seg], seg != "seg1") for s in SEEDS for arm in ARMS])
    if user_stopped():
        raise RuntimeError("stopped by the user")
    if not segment_done(seg):
        raise RuntimeError(f"{seg} incomplete")


# ------------------------------------------------------------------ measures

def w_of(mean_g):
    """w(s) for s = W .. len(mean_g) (index s - W)."""
    return V.window_means(mean_g, W)


def summarise(mean_g, extinct_at, upto, rows=None, cpu_s=0.0):
    """Measures of one run observed up to state upto (all states <= upto simulated, or the run died out earlier).
    w is defined from state 1,000 to the last living state."""
    g = np.asarray(mean_g[:upto], np.float64)
    ext = extinct_at >= 0 and extinct_at <= upto
    last = int(np.argmax(np.isnan(g))) if np.isnan(g).any() else len(g)   # number of living states recorded
    if ext:
        last = min(last, extinct_at)
    live = g[:last]
    w = w_of(live) if len(live) >= W else np.zeros(0)
    s = np.arange(W, W + len(w))
    up = np.flatnonzero(w >= FLOOR)
    est = np.flatnonzero(w >= EST)
    s_rise = int(s[up[0]]) if len(up) else None
    s_E = int(s[est[0]]) if len(est) else None
    pre = w[: est[0]] if len(est) else w
    false_starts = int(((pre[:-1] >= FLOOR) & (pre[1:] < FLOOR)).sum()) if len(pre) > 1 else 0
    if s_E is not None:
        after = w[est[0]:]
        falls_after_E = int(((after[:-1] >= FLOOR) & (after[1:] < FLOOR)).sum())
        min_w_after_E = float(after.min())
        unbroken = bool((after >= FLOOR).all())
    else:
        falls_after_E, min_w_after_E, unbroken = 0, None, False
    out = dict(extinct=bool(ext), extinct_at=int(extinct_at) if ext else None, last_state=int(last), s_rise=s_rise,
               s_E=s_E, false_starts=false_starts, falls_after_E=falls_after_E, min_w_after_E=min_w_after_E,
               unbroken_since_E=unbroken, w_end=float(w[-1]) if len(w) else None,
               max_w=float(w.max()) if len(w) else None, cpu_s=float(cpu_s))
    if not ext and last == upto and last > 0:
        out["last100"] = float(live[-LAST100:].mean())
        out["last5000"] = float(live[-LAST5000:].mean())
    out["recovered_after_fall"] = bool(out["falls_after_E"] > 0 and len(w) and w[-1] >= FLOOR)
    out["holds_relaxed"] = bool((not ext) and last == upto and s_E is not None and s_E <= upto - W and unbroken
                                and out.get("last100", 0.0) >= FLOOR)       # established any time before the end
    if rows is not None and len(rows):
        r = np.asarray(rows)
        r = r[r[:, 0] <= upto]
        lo, hi = r[r[:, 1] < FLOOR, 9], r[r[:, 1] >= EST, 9]
        out["n_mean_low"] = float(lo.mean()) if len(lo) else None          # population while mean g < 0.5
        out["n_mean_established"] = float(hi.mean()) if len(hi) else None  # population while mean g >= 0.9
        out["max_d0"], out["max_dhalf"] = (int(r[:, 7].max()), int(r[:, 8].max())) if len(r) else (0, 0)
        out["n_end"] = int(r[-1, 9]) if len(r) else None
    return out


def holds(r, states=E.STATES):
    """Registered hold: lives to the end, established by EST_BY, w >= floor without a break from establishment on,
    mean g of the last 100 states >= floor."""
    return bool((not r["extinct"]) and r["last_state"] == states and r["s_E"] is not None and r["s_E"] <= EST_BY
                and r["unbroken_since_E"] and r["last100"] >= FLOOR)


def x_below(r, states=E.STATES):
    """(E2) counts an X run that lives to the end with mean g over the last 5,000 states below the floor."""
    return bool((not r["extinct"]) and r["last_state"] == states and r["last5000"] < FLOOR)


def criteria(T, X, states=E.STATES):
    """(E1)-(E3) for one setting: T and X are the summaries of its two arms."""
    hT = sum(holds(r, states) for r in T)
    hX = sum(holds(r, states) for r in X)
    below = sum(x_below(r, states) for r in X)
    p3 = float(fisher_exact([[hT, len(T) - hT], [hX, len(X) - hX]], alternative="greater")[1])
    crit = {"E1": hT >= E1_MIN, "E2": below >= E2_MIN, "E3": p3 < E3_P}
    return dict(holds_T=hT, holds_X=hX, below_X=below, p_E3=p3, criteria=crit)


def verdict(user_stop, budget_stop, x_extinct_share, interim_stop, crit):
    if user_stop:
        return "incomplete, no verdict (stopped by the user)"
    if budget_stop:
        return "inconclusive (budget stop)"
    if x_extinct_share > X_EXTINCT_MAX:
        return "inconclusive (more than 5% of X runs died out)"
    if interim_stop:
        return f"failed (stopped at the interim: {interim_stop})"
    if crit is None:
        raise RuntimeError("no criteria")
    missed = [k for k, v in crit.items() if not v]
    return "passed" if not missed else "failed: " + ", ".join(missed)


def interim_rules(T, X, cpu_spent_s, cpu_X_s, states_done=INTERIM_STATE, states=E.STATES):
    """Kill and budget rules at state 300,000. T, X: summaries up to states_done."""
    fut = sum((not r["extinct"]) and r["s_E"] is not None and r["s_E"] <= states_done and r["unbroken_since_E"]
              for r in T)
    x_above = sum((not r["extinct"]) and r["w_end"] is not None and r["w_end"] >= FLOOR for r in X)
    rest = states - states_done
    proj_T = sum(0 if r["extinct"] else rest for r in T) * EST_CPU_PER_STATE   # every live T run established
    x_rate = cpu_X_s / max(1, sum(r["last_state"] for r in X))       # the X arm's first-half cost per state
    proj_X = sum(0 if r["extinct"] else rest * (EST_CPU_PER_STATE if r["s_E"] is not None else x_rate) for r in X)
    total_h = (cpu_spent_s + proj_T + proj_X) / 3600
    stop = None
    if fut < FUTILITY_MIN:
        stop = "futility (T)"
    elif x_above > X_KILL_MAX:
        stop = "the control gained helping (X)"
    return dict(established_unbroken_T=int(fut), x_above_floor=int(x_above), projected_total_cpu_h=float(total_h),
                budget_stop=bool(total_h > BUDGET_CPU_H), kill=stop)


# ------------------------------------------------------------------ stages

def run_end(run):
    """The state a run has been observed to (its extinction counts as observed to the end)."""
    return E.STATES if run["extinct_at"] >= 0 else run["next_block"] * E.BLOCK


def summaries(upto):
    """upto: a state, or None for each run's own observed endpoint (after a user stop)."""
    out = {}
    for arm in ARMS:
        out[arm] = []
        for s in SEEDS:
            run = load_run(arm, s, must_exist=upto is not None)    # after a user stop a run may not have started
            u = run_end(run) if upto is None else upto
            r = summarise(run["mean_g"], run["extinct_at"], u, run["rows"], run["cpu_s"])
            r["observed_to"] = int(u)
            r["cpu_blocks"] = [float(x) for x in run["cpu_blocks"]]
            r["seed"] = s
            out[arm].append(r)
    return out


def stage_look():
    S = summaries(LOOK_STATE)
    cpu = sum(r["cpu_s"] for a in ARMS for r in S[a])
    res = {}
    for a in ARMS:
        L_ = S[a]
        res[a] = dict(first_rise=sum(r["s_rise"] is not None for r in L_),
                      above_floor_now=sum((r["w_end"] or 0) >= FLOOR and not r["extinct"] for r in L_),
                      established=sum(r["s_E"] is not None for r in L_), extinct=sum(r["extinct"] for r in L_),
                      n_end_established=[r.get("n_end") for r in L_ if r["s_E"] is not None])
    rest = (E.STATES - LOOK_STATE)
    proj_naive = cpu * E.STATES / LOOK_STATE / 3600
    proj_high = (cpu + sum(len(SEEDS) * rest * EST_CPU_PER_STATE for a in ARMS if a[0] == "T")
                 + sum(r["cpu_s"] for a in ARMS if a[0] == "X" for r in S[a]) * rest / LOOK_STATE) / 3600
    _save_json(DATA / "look.json", dict(state=LOOK_STATE, arms=res, cpu_h_spent=cpu / 3600,
                                        projected_cpu_h_at_current_rate=proj_naive,
                                        projected_cpu_h_all_T_established=proj_high,
                                        code_sha=code_sha(), commit=git_commit()))
    print(json.dumps(res, indent=1), f"cpu {cpu / 3600:.1f} h, projected {proj_naive:.0f}-{proj_high:.0f} h")


def stage_interim():
    """Per setting: futility (T) and control (X) kill rules; the budget over all arms."""
    S = summaries(INTERIM_STATE)
    cpu = sum(r["cpu_s"] for a in ARMS for r in S[a])
    res = dict(settings={}, cpu_h_spent=cpu / 3600, code_sha=code_sha(), commit=git_commit())
    proj = cpu
    for st in SETTINGS:
        T, X = S["T" + st], S["X" + st]
        r_ = interim_rules(T, X, 0.0, sum(r["cpu_s"] for r in X))
        proj += r_["projected_total_cpu_h"] * 3600
        r_.update(extinct_T=sum(r["extinct"] for r in T), extinct_X=sum(r["extinct"] for r in X))
        res["settings"][st] = r_
    res["projected_total_cpu_h"] = proj / 3600
    res["budget_stop"] = bool(proj / 3600 > BUDGET_CPU_H)
    res["kill"] = {st: v["kill"] for st, v in res["settings"].items()}
    _save_json(DATA / "interim.json", res)
    print(json.dumps(res, indent=1))


def interim_continue():
    """seg3 runs unless the budget stops everything or every setting was killed (a killed setting's runs still continue,
    so that the other settings keep their batch; its verdict is fixed by the kill)."""
    d = _load("interim.json")
    return (not d["budget_stop"]) and any(k is None for k in d["kill"].values())


def common_state():
    """The furthest state every run has reached (or died out before)."""
    return min(run_end(load_run(arm, s)) for arm in ARMS for s in SEEDS)


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return float(np.mean(xs)) if xs else None


def stage_analyse():
    user_stop = (DATA / "user_stop.json").exists()
    interim = _load("interim.json") if (DATA / "interim.json").exists() else dict(kill={st: None for st in SETTINGS},
                                                                                     budget_stop=False)
    complete = (not user_stop) and interim_continue() and segment_done("seg3")
    upto = E.STATES if complete else (None if user_stop else INTERIM_STATE)
    S = summaries(upto)
    out = dict(observed_to=upto if upto is not None else "each run's own endpoint", common_state=common_state(),
               interim=interim, settings={}, cpu_h=sum(r["cpu_s"] for a in ARMS for r in S[a]) / 3600,
               runs=S, code_sha=code_sha(), commit=git_commit())
    for st in SETTINGS:
        T, X = S["T" + st], S["X" + st]
        x_ext = sum(r["extinct"] for r in X) / len(X)
        crit = criteria(T, X) if complete else None
        v = verdict(user_stop, interim["budget_stop"], x_ext, interim["kill"][st], crit["criteria"] if crit else None)
        est_times = sorted(r["s_E"] for r in T if r["s_E"] is not None)
        mv = np.sum([np.asarray(load_run("T" + st, s_)["mv"]) for s_ in SEEDS], axis=0)
        out["settings"][st] = dict(
            setting=SETTINGS[st], verdict=v, criteria=crit, extinct_T=sum(r["extinct"] for r in T),
            extinct_X=sum(r["extinct"] for r in X),
            established_T_by={k: sum(t <= k for t in est_times) for k in (60_000, 150_000, 300_000, 450_000, 600_000)},
            established_T=len(est_times), falls_after_E_T=sum(r["falls_after_E"] > 0 for r in T),
            max_w_X=max((r["max_w"] or 0) for r in X), recovered_after_fall_T=sum(r["recovered_after_fall"] for r in T),
            holds_relaxed_T=sum(r["holds_relaxed"] for r in T), n_mean_low_T=_mean([r.get("n_mean_low") for r in T]),
            n_mean_established_T=_mean([r.get("n_mean_established") for r in T]),
            chase_T=dict(chases=float(mv[0]), caught=float(mv[1]), helped=float(mv[2]), caught_helped=float(mv[3]),
                         helps=float(mv[6]), skipped_turns=float(mv[7])))
        print(st, v)
    _save_json(DATA / "analysis.json", out)
    print(json.dumps({k: out[k] for k in out if k != "runs"}, indent=1, default=str))


def main(stage):
    check_inherited()
    if stage != "analyse" and user_stopped():
        raise SystemExit("stopped by the user (data/user_stop.json): only analyse may run")
    if stage == "seg1":
        run_segment("seg1")
    elif stage == "look":
        if not segment_done("seg1"):
            raise RuntimeError("seg1 not complete")
        stage_look()
    elif stage == "seg2":
        if not segment_done("seg1"):
            raise RuntimeError("seg1 not complete")
        _load("look.json")
        run_segment("seg2")
    elif stage == "interim":
        if not segment_done("seg2"):
            raise RuntimeError("seg2 not complete")
        stage_interim()
    elif stage == "seg3":
        if not segment_done("seg2"):
            raise RuntimeError("seg2 not complete")
        if not interim_continue():
            print("interim stopped the run: seg3 not run")
            return
        run_segment("seg3")
    elif stage == "analyse":
        if not (DATA / "user_stop.json").exists():
            _load("interim.json")
            if interim_continue() and not segment_done("seg3"):
                raise RuntimeError("seg3 not complete")
        stage_analyse()
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main(sys.argv[1])
