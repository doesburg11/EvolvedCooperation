"""Runner and analysis of rung 17d (PREREGISTRATION.md in this folder).

From the repo root, per stage (each refuses to start before the stages it follows are complete):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold.run_threshold <stage>

Stages, in order:
  partB    the dilemma runs at every b (short)
  seg1     Part 1 to state 60,000
  look     first look (informs the user; no kill rule)
  seg2     Part 1 to state 300,000, and all of Part 2 (200,000 states)
  budget   budget check (stop if the projected total exceeds 250 CPU-hours)
  seg3     Part 1 to state 600,000, only if the budget check did not stop the run
  analyse  classifications, claims C1 and C2, verdicts
A user stop is recorded by writing data/user_stop.json; runs then halt at their next block boundary.
Raw output: ~/simulation_results/ir_rung17d/ (one checkpoint per run); summaries in data/.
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
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import threshold as TH

HERE = Path(__file__).resolve().parent
LAD = HERE.parent
REPO = HERE.parents[4]
RAW = Path.home() / "simulation_results" / "ir_rung17d"
DATA = HERE / "data"
WORKERS = 30

B_P1 = (2.5, 2.0)
B_P2 = (3.0, 2.5, 2.0, 1.5, 1.25)
B_B = (3.0, 2.5, 2.0, 1.5, 1.25)
P1_SEEDS = tuple(range(3000, 3100))
P2_N = 100
P2_SEED0 = 4000
ARMS = ("T", "X")
P1_STATES = 600_000
P2_STATES = 200_000
BLOCK = TH.BLOCK
P1_SEG_END = {"seg1": 3, "seg2": 15, "seg3": 30}
P2_BLOCKS = P2_STATES // BLOCK
MIX_SEEDS = tuple(range(5000, 5020))
PURE_SEEDS = tuple(range(5020, 5030))
BOOT = 10_000
FLOOR, EST, W = 0.5, 0.9, 1000
FAIL_MAX, PASS_MIN, X_NEVER_MIN, REF_MIN, EXT_MAX = 20, 80, 90, 90, 5
BUDGET_CPU_H = 250.0
EST_CPU_PER_STATE = 6.8 / 1000
P2_CPU_PER_STATE = 5.6 / 1000

INHERITED_COMMIT = "09f0e2c"               # rung 17c's verdict
INHERITED = ("level2_lasts/model.py", "level2_lasts/lasts.py", "rung17b_imitation/run.py", "level1/level1.py",
             "rung17c_emergence/emergence.py", "rung17c_emergence/run_emergence.py")

assert P1_STATES == TH.E.STATES and P2_STATES % BLOCK == 0


# ------------------------------------------------------------------ identity

def code_sha():
    files = [LAD / f for f in INHERITED] + [HERE / "threshold.py", HERE / "run_threshold.py"]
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

def _bs(b):
    return f"{b:g}"


def ckpt_path(part, b, arm, key):
    return RAW / (f"p1_b{_bs(b)}_{arm}_{key}.npz" if part == 1 else f"p2_b{_bs(b)}_{key}.npz")


def p2_sources():
    """The first P2_N rung-17c T runs that held, in seed order."""
    a = json.loads((RE.DATA / "analysis.json").read_text())
    if a["code_sha"] != RE.code_sha():
        raise RuntimeError("rung 17c analysis from other code")
    held = sorted(r["seed"] for r in a["runs"]["T"] if RE.holds(r))
    if len(held) < P2_N:
        raise RuntimeError("too few held rung-17c runs")
    return held[:P2_N]


def _p2_start(i):
    src = RE.load_run("T", p2_sources()[i], must_exist=True)
    if src["next_block"] != TH.E.N_BLOCKS or src["state"] is None or src["extinct_at"] >= 0:
        raise RuntimeError("rung-17c source run not at its end")
    return TH.continuation(src["state"], P2_STATES)


def load_run(part, b, arm, key, must_exist=False):
    p = ckpt_path(part, b, arm, key)
    if not p.exists():
        if must_exist:
            raise RuntimeError(f"{p.name}: checkpoint missing")
        return TH.new_run(P1_STATES) if part == 1 else _p2_start(key)
    d = np.load(p)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{p.name}: other code")
    return TH.from_arrays(d)


def save_run(part, b, arm, key, run):
    p = ckpt_path(part, b, arm, key)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, code_sha=code_sha(), **TH.to_arrays(run))
    os.replace(tmp, p)


def _job(part, b, arm, key, upto, must_exist):
    run = load_run(part, b, arm, key, must_exist)
    seed = key if part == 1 else P2_SEED0 + key
    states = P1_STATES if part == 1 else P2_STATES
    while run["next_block"] < upto and run["extinct_at"] < 0:
        if user_stopped():
            break
        run = TH.run_block(arm, seed, run, b, states=states)
        save_run(part, b, arm, key, run)
    return f"p{part} b{_bs(b)} {arm} {key} block {run['next_block']}" + (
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
    return [(1, b, arm, s) for s in P1_SEEDS for b in B_P1 for arm in ARMS]


def p2_jobs():
    return [(2, b, "T", i) for i in range(P2_N) for b in B_P2]


def _done(jobs, upto):
    for part, b, arm, key in jobs:
        p = ckpt_path(part, b, arm, key)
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

def run_end(run, states):
    return states if run["extinct_at"] >= 0 else run["next_block"] * BLOCK


def p1_summary(run, upto):
    r = RE.summarise(run["mean_g"], run["extinct_at"], upto, run["rows"], run["cpu_s"])
    r["established"] = r["s_E"] is not None
    r["observed_to"] = int(upto)
    return r


def p2_summary(run, upto=P2_STATES):
    """A run lasts if it lives to upto, w >= floor at every s from W to upto, and mean g of the last 100 states >= floor."""
    g = np.asarray(run["mean_g"][:upto], np.float64)
    ext = run["extinct_at"] >= 0 and run["extinct_at"] <= upto
    last = int(np.argmax(np.isnan(g))) if np.isnan(g).any() else len(g)
    if ext:
        last = min(last, run["extinct_at"])
    live = g[:last]
    w = RE.w_of(live) if len(live) >= W else np.zeros(0)
    below = np.flatnonzero(w < FLOOR)
    first_fall = int(below[0] + W) if len(below) else None
    complete = (not ext) and last == upto
    lasts = bool(complete and len(w) and not len(below) and live[-100:].mean() >= FLOOR)
    rows = np.asarray(run["rows"])
    rows = rows[rows[:, 0] <= upto] if len(rows) else rows
    return dict(extinct=bool(ext), extinct_at=int(run["extinct_at"]) if ext else None, last_state=int(last),
                lasts=lasts, first_fall=first_fall, min_w=float(w.min()) if len(w) else None,
                w_end=float(w[-1]) if len(w) else None,
                recovered_after_fall=bool(first_fall is not None and (w[below[0]:] >= FLOOR).any()),
                above_floor_at_end=bool(len(w) and w[-1] >= FLOOR),
                n_mean=float(rows[:, 9].mean()) if len(rows) else None, cpu_s=float(run["cpu_s"]),
                observed_to=int(upto))


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (None, None)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def classify_p1(est_T, never_X):
    if est_T <= FAIL_MAX:
        return "fails to arise"
    if est_T >= PASS_MIN and never_X >= X_NEVER_MIN:
        return "arises"
    return "undecided"


def classify_p2(n_lasts):
    if n_lasts <= FAIL_MAX:
        return "fails to last"
    if n_lasts >= PASS_MIN:
        return "lasts"
    return "undecided"


def verdict_c1(user_stop, budget_stop, cls_2, ext_T, ext_X):
    if user_stop:
        return "incomplete, no verdict"
    if budget_stop or ext_T > EXT_MAX or ext_X > EXT_MAX:
        return "inconclusive"
    return {"fails to arise": "supported", "arises": "contradicted"}.get(cls_2, "undecided")


def verdict_c2(user_stop, budget_stop, ref_lasts, cls, ext):
    """cls, ext: dicts by b over 1.5 and 1.25 (cls) and over 3, 1.5 and 1.25 (ext)."""
    if user_stop:
        return "incomplete, no verdict"
    if budget_stop or ref_lasts < REF_MIN or any(v > EXT_MAX for v in ext.values()):
        return "inconclusive"
    if all(c == "fails to last" for c in cls.values()):
        return "supported"
    if any(c == "lasts" for c in cls.values()):
        return "contradicted"
    return "undecided"


def _q(x, p):
    return float(np.quantile(x, p))


def analyse_partB(d):
    out = {}
    for bkey, v in d["by_b"].items():
        sh = np.array([r["share"] for r in v["mix"]])
        rng = np.random.default_rng(0)
        bm = np.array([sh[rng.integers(0, len(sh), len(sh))].mean() for _ in range(BOOT)])
        c = np.array([r["mean_n"] for r in v["pure"] if r["kind"] == "C"])
        dd = np.array([r["mean_n"] for r in v["pure"] if r["kind"] == "D"])
        rng = np.random.default_rng(1)
        bd = np.array([c[rng.integers(0, len(c), len(c))].mean() - dd[rng.integers(0, len(dd), len(dd))].mean()
                       for _ in range(BOOT)])
        within, group = _q(bm, 0.975) < 0.5, _q(bd, 0.025) > 0.0
        out[bkey] = dict(mean_share=float(sh.mean()), share_hi=_q(bm, 0.975), within_group_disadvantage=bool(within),
                         mean_n_all_disc=float(c.mean()), mean_n_all_alld=float(dd.mean()), diff_lo=_q(bd, 0.025),
                         group_benefit=bool(group), dilemma="yes" if within and group else "not shown",
                         extinct=int(sum(r["extinct"] for r in v["mix"] + v["pure"])))
    return out


# ------------------------------------------------------------------ stages

def _b_job(kind, seed, b):
    t0 = time.process_time()
    if kind == "mix":
        r = dict(b=b, seed=seed, **TH.run_mixed(seed, b))
    else:
        r = dict(b=b, kind=kind, seed=seed, **TH.run_pure(kind, seed, b))
    r["cpu_s"] = time.process_time() - t0
    return r


def stage_partB():
    todo = [("mix", s, b) for b in B_B for s in MIX_SEEDS] + \
           [(k, s, b) for b in B_B for k in ("C", "D") for s in PURE_SEEDS]
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(_b_job, *zip(*todo)))
    by_b = {_bs(b): dict(mix=[r for r in res if r["b"] == b and "kind" not in r],
                         pure=[r for r in res if r["b"] == b and "kind" in r]) for b in B_B}
    _save_json(DATA / "partB.json", dict(by_b=by_b, cpu_s=float(sum(r["cpu_s"] for r in res)), code_sha=code_sha(),
                                        commit=git_commit()))


def _p1_summaries(upto):
    S = {}
    for b in B_P1:
        for arm in ARMS:
            L_ = []
            for s in P1_SEEDS:
                run = load_run(1, b, arm, s, must_exist=upto is not None)
                u = run_end(run, P1_STATES) if upto is None else upto
                r = p1_summary(run, u)
                r["seed"] = s
                L_.append(r)
            S[f"{_bs(b)}_{arm}"] = L_
    return S


def _p2_summaries(upto=P2_STATES, own_end=False):
    S = {}
    for b in B_P2:
        L_ = []
        for i in range(P2_N):
            p = ckpt_path(2, b, "T", i)
            if not p.exists():
                continue
            run = load_run(2, b, "T", i, must_exist=True)
            r = p2_summary(run, run_end(run, P2_STATES) if own_end else upto)
            r["i"], r["seed"] = i, P2_SEED0 + i
            L_.append(r)
        S[_bs(b)] = L_
    return S


def stage_look():
    S = _p1_summaries(P1_SEG_END["seg1"] * BLOCK)
    res = {k: dict(first_rise=sum(r["s_rise"] is not None for r in v), established=sum(r["established"] for r in v),
                   above_floor_now=sum((r["w_end"] or 0) >= FLOOR and not r["extinct"] for r in v),
                   extinct=sum(r["extinct"] for r in v)) for k, v in S.items()}
    cpu1 = sum(r["cpu_s"] for v in S.values() for r in v)
    rest = P1_STATES - P1_SEG_END["seg1"] * BLOCK
    proj_naive = cpu1 * P1_STATES / (P1_SEG_END["seg1"] * BLOCK) / 3600
    proj_high = (cpu1 + sum(rest * EST_CPU_PER_STATE for k, v in S.items() if k.endswith("T") for r in v)
                 + sum(r["cpu_s"] * rest / (P1_SEG_END["seg1"] * BLOCK) for k, v in S.items() if k.endswith("X")
                       for r in v)) / 3600
    p2_upper = len(p2_jobs()) * P2_STATES * P2_CPU_PER_STATE / 3600
    pb = analyse_partB(_load("partB.json"))
    _save_json(DATA / "look.json", dict(state=P1_SEG_END["seg1"] * BLOCK, part1=res, partB=pb,
                                        cpu_h_spent_part1=cpu1 / 3600,
                                        total_projected_cpu_h_range=(proj_naive, proj_high + p2_upper),
                                        part1_projected_cpu_h_current_rate=proj_naive,
                                        part1_projected_cpu_h_all_T_established=proj_high,
                                        part2_cpu_h_upper=p2_upper, code_sha=code_sha(), commit=git_commit()))
    print(json.dumps(res, indent=1), f"part 1 cpu {cpu1 / 3600:.1f} h, projected {proj_naive:.0f}-{proj_high:.0f} h;"
          f" part 2 at most {p2_upper:.0f} h")


def budget_rule(S1, S2, states_done, extra_s=0.0):
    """S1: Part 1 summaries at states_done; S2: Part 2 summaries (each at its own end). Each living Part 1 run is
    projected at 6.8 CPU-seconds per 1,000 states if established, otherwise at its own first-half rate (corrected
    before the run, PREREGISTRATION.md section "Budget check")."""
    rest = P1_STATES - states_done
    spent = (sum(r["cpu_s"] for v in S1.values() for r in v) + sum(r["cpu_s"] for v in S2.values() for r in v)
             + extra_s)                                     # extra_s: Part B's CPU time
    proj = 0.0
    for v in S1.values():
        for r in v:
            if r["extinct"]:
                continue
            proj += rest * (EST_CPU_PER_STATE if r["established"] else r["cpu_s"] / max(1, r["last_state"]))
    for v in S2.values():
        for r in v:
            if not r["extinct"]:
                proj += (P2_STATES - r["observed_to"]) * P2_CPU_PER_STATE
    missing = len(p2_jobs()) - sum(len(v) for v in S2.values())
    proj += missing * P2_STATES * P2_CPU_PER_STATE
    total = (spent + proj) / 3600
    return dict(cpu_h_spent=spent / 3600, projected_total_cpu_h=total, budget_stop=bool(total > BUDGET_CPU_H))


def stage_budget():
    if (DATA / "budget.json").exists():
        raise RuntimeError("budget check already made: it is not repeated")
    st = P1_SEG_END["seg2"] * BLOCK
    res = budget_rule(_p1_summaries(st), _p2_summaries(own_end=True), st, _load("partB.json")["cpu_s"])
    res.update(state=st, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "budget.json", res)
    print(json.dumps(res, indent=1))


def budget_continue():
    return not _load("budget.json")["budget_stop"]


def _times(xs):
    xs = sorted(x for x in xs if x is not None)
    return dict(n=len(xs), q25=_q(xs, 0.25) if xs else None, median=_q(xs, 0.5) if xs else None,
                q75=_q(xs, 0.75) if xs else None)


def stage_analyse():
    user_stop = user_stopped()
    budget = _load("budget.json") if (DATA / "budget.json").exists() else dict(budget_stop=False)
    complete = (not user_stop) and (not budget["budget_stop"]) and p1_done("seg3") and p2_done()
    p1_upto = P1_STATES if complete else (None if user_stop else P1_SEG_END["seg2"] * BLOCK)
    S1 = _p1_summaries(p1_upto)
    S2 = _p2_summaries(own_end=user_stop)
    p1 = {}
    for b in B_P1:
        T, X = S1[f"{_bs(b)}_T"], S1[f"{_bs(b)}_X"]
        est_T = sum(r["established"] for r in T)
        never_X = sum(not r["established"] for r in X)
        holds_T = sum(RE.holds(r) for r in T) if complete else None
        below_X = sum(RE.x_below(r) for r in X) if complete else None
        p1[_bs(b)] = dict(established_T=est_T, established_T_ci=wilson(est_T, len(T)), never_established_X=never_X,
                          never_established_X_ci=wilson(never_X, len(X)),
                          classification=classify_p1(est_T, never_X) if complete else "not classified (incomplete)",
                          holds_T=holds_T, holds_T_ci=wilson(holds_T, len(T)) if complete else None, below_X=below_X,
                          classification_by_holds_17c=(None if not complete else
                                                       ("holds" if holds_T >= PASS_MIN and below_X >= X_NEVER_MIN
                                                        else "fails" if holds_T <= FAIL_MAX else "undecided")),
                          extinct_T=sum(r["extinct"] for r in T), extinct_X=sum(r["extinct"] for r in X),
                          first_rise_T=_times([r["s_rise"] for r in T]), s_E_T=_times([r["s_E"] for r in T]),
                          false_starts_T=sum(r["false_starts"] for r in T),
                          max_w_X=max((r["max_w"] or 0) for r in X), max_w_T=max((r["max_w"] or 0) for r in T))
    p2 = {}
    for b in B_P2:
        v = S2[_bs(b)]
        n_l = sum(r["lasts"] for r in v)
        p2[_bs(b)] = dict(runs=len(v), lasts=n_l, lasts_ci=wilson(n_l, len(v)),
                          classification=classify_p2(n_l) if complete else "not classified (incomplete)",
                          extinct=sum(r["extinct"] for r in v), first_fall=_times([r["first_fall"] for r in v]),
                          recovered_after_fall=sum(r["recovered_after_fall"] for r in v),
                          n_mean=float(np.mean([r["n_mean"] for r in v if r["n_mean"] is not None])) if v else None)
    ref = p2["3"]["lasts"]
    c1 = verdict_c1(user_stop, budget["budget_stop"], p1["2"]["classification"], p1["2"]["extinct_T"],
                    p1["2"]["extinct_X"])
    c2 = verdict_c2(user_stop, budget["budget_stop"], ref,
                    {k: p2[k]["classification"] for k in ("1.5", "1.25")},
                    {k: p2[k]["extinct"] for k in ("3", "1.5", "1.25")})
    if not complete and not user_stop and not budget["budget_stop"]:
        raise RuntimeError("analysis before the run is complete")
    pb = analyse_partB(_load("partB.json")) if (DATA / "partB.json").exists() else None
    cpu = sum(r["cpu_s"] for v in S1.values() for r in v) + sum(r["cpu_s"] for v in S2.values() for r in v)
    out = dict(C1=c1, C2=c2, part2_valid=bool(ref >= REF_MIN) if complete else None, part1=p1, part2=p2, partB=pb, budget=budget,
               user_stop=user_stop, cpu_h=cpu / 3600, p2_sources=p2_sources(), runs1=S1, runs2=S2,
               code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print("C1:", c1, " C2:", c2)
    print(json.dumps({k: out[k] for k in ("part2_valid", "part1", "part2", "partB", "budget", "cpu_h")}, indent=1))


def main(stage):
    check_inherited()
    if stage != "analyse" and user_stopped():
        raise SystemExit("stopped by the user (data/user_stop.json): only analyse may run")
    if stage == "partB":
        stage_partB()
    elif stage == "seg1":
        run_jobs([j + (P1_SEG_END["seg1"], False) for j in p1_jobs()])
        if not p1_done("seg1"):
            raise RuntimeError("seg1 incomplete")
    elif stage == "look":
        if not p1_done("seg1"):
            raise RuntimeError("seg1 not complete")
        stage_look()
    elif stage == "seg2":
        if not p1_done("seg1"):
            raise RuntimeError("seg1 not complete")
        _load("look.json")
        _load("partB.json")
        run_jobs([j + (P1_SEG_END["seg2"], True) for j in p1_jobs()] + [j + (P2_BLOCKS, False) for j in p2_jobs()])
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 incomplete")
    elif stage == "budget":
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        stage_budget()
    elif stage == "seg3":
        if not (p1_done("seg2") and p2_done()):
            raise RuntimeError("seg2 not complete")
        if not budget_continue():
            print("budget check stopped the run: seg3 not run")
            return
        run_jobs([j + (P1_SEG_END["seg3"], True) for j in p1_jobs()])
        if not p1_done("seg3"):
            raise RuntimeError("seg3 incomplete")
    elif stage == "analyse":
        if not user_stopped():
            _load("budget.json")
            if budget_continue() and not p1_done("seg3"):
                raise RuntimeError("seg3 not complete")
        stage_analyse()
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main(sys.argv[1])
