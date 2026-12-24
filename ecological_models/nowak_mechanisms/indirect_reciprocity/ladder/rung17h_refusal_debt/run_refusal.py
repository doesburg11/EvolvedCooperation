"""Runner and analysis of rung 17h (PREREGISTRATION.md in this folder): rung 17g's runner (copied) with new seeds and the
model copy in which an unpaid charge becomes a debt. Established helping continued 200,000 states with
a charge on refusals by standing (rcost 0, 0.5, 1 times the cost of helping), from the same starts and seeds.

From the repo root, per stage (each refuses to start before the stages it follows are complete):
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17h_refusal_debt.run_refusal <stage>

Stages, in order:
  seg1     all arms to state 100,000
  interim  the registered interim check (validity at 100,000; writes data/interim.json; stops the run if invalid)
  seg2     all arms to state 200,000
  analyse  C1, C2, the reported numbers
A user stop is recorded by writing data/user_stop.json; runs then halt at their next block boundary.
Raw output: ~/simulation_results/ir_rung17h/; summaries in data/. Measures are rung 17d's functions, imported unedited.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from math import comb
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17d_benefit_threshold import run_threshold as RD
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17h_refusal_debt import model as MM
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17h_refusal_debt import refuse_run as RR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17c_emergence import run_emergence as RE

HERE = Path(__file__).resolve().parent
LAD = HERE.parent
REPO = HERE.parents[4]
RAW = Path.home() / "simulation_results" / "ir_rung17h"
DATA = HERE / "data"
WORKERS = 30

ARMS = {"A0": 0.0, "A05": 0.5, "A1": 1.0}   # arm -> rcost (charge on a refusal by standing, in units of the cost c)
P2_N = 100
P2_SEED0 = 5000                             # seeds 5000 + i (new: rung 17g used 4000 + i), starts RD.p2_sources()[i]
P2_STATES = 200_000
BLOCK = RR.BLOCK
SEG_END = {"seg1": 5, "seg2": 10}           # blocks of 20,000 states (rung 17c's BLOCK)
GAP_MIN = 20                                # C1: lasting(A0) - lasting(A1) >= 20
P_MAX = 0.01                                # C1: one-sided sign test on discordant pairs
EXT_MAX = 5                                 # died out per arm (of 100)
UNPAID_MAX = 0.01                           # unpaid share of the charges due, per charged arm
WIN = (100_000, 200_000)                    # window (lo, hi] for mean strictness and census
BOOT = 10_000
BOOT_SEED = 17_008

INHERITED_COMMIT = "82652e6"                # rung 17g's verdict
INHERITED = ("level2_lasts/model.py", "level2_lasts/lasts.py", "rung17b_imitation/run.py", "level1/level1.py",
             "rung17c_emergence/emergence.py", "rung17c_emergence/run_emergence.py",
             "rung17d_benefit_threshold/threshold.py", "rung17d_benefit_threshold/run_threshold.py",
             "rung17f_partial_charge/model.py", "rung17f_partial_charge/charge_run.py",
             "rung17g_refusal_cost/model.py", "rung17g_refusal_cost/refuse_run.py", "rung17g_refusal_cost/run_refusal.py")

assert P2_STATES == RD.P2_STATES and BLOCK == 20_000 and P2_STATES == SEG_END["seg2"] * BLOCK


# ------------------------------------------------------------------ identity

def code_sha():
    files = [LAD / f for f in INHERITED] + [HERE / "model.py", HERE / "refuse_run.py", HERE / "run_refusal.py"]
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


def user_stopped():
    return (DATA / "user_stop.json").exists()


# ------------------------------------------------------------------ runs

def ckpt_path(arm, i):
    return RAW / f"p2_{arm}_{i}.npz"


def _start(i):
    src = RE.load_run("T", RD.p2_sources()[i], must_exist=True)
    if src["next_block"] != RR.E.N_BLOCKS or src["state"] is None or src["extinct_at"] >= 0:
        raise RuntimeError("rung-17c source run not at its end")
    return RR.continuation(src["state"], P2_STATES)


def load_run(arm, i, must_exist=False):
    p = ckpt_path(arm, i)
    if not p.exists():
        if must_exist:
            raise RuntimeError(f"{p.name}: checkpoint missing")
        run = _start(i)
        run["mv"] = np.zeros(MM.NMV)
        return run
    d = np.load(p)
    if str(d["code_sha"]) != code_sha():
        raise RuntimeError(f"{p.name}: other code")
    run = RR.from_arrays(d)
    run["mv"] = np.array(d["mv"], np.float64)
    return run


def save_run(arm, i, run):
    p = ckpt_path(arm, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.stem + ".tmp.npz")
    np.savez_compressed(tmp, code_sha=code_sha(), mv=run["mv"], **RR.to_arrays(run))
    os.replace(tmp, p)


def _job(arm, i, upto):
    run = load_run(arm, i)
    while run["next_block"] < upto and run["extinct_at"] < 0:
        if user_stopped():
            break
        run = RR.run_block("T", P2_SEED0 + i, run, ARMS[arm], states=P2_STATES)
        save_run(arm, i, run)
    return f"{arm} {i} block {run['next_block']}" + (f" extinct {run['extinct_at']}" if run["extinct_at"] >= 0 else "")


def jobs():
    """Interleaved by start so that every arm advances together."""
    return [(arm, i) for i in range(P2_N) for arm in ARMS]


def _done(upto):
    for arm, i in jobs():
        p = ckpt_path(arm, i)
        if not p.exists():
            return False
        d = np.load(p)
        if str(d["code_sha"]) != code_sha():
            raise RuntimeError(f"{p.name}: other code")
        if int(d["next_block"]) < upto and int(d["extinct_at"]) < 0:
            return False
    return True


def run_seg(seg):
    if user_stopped():
        raise RuntimeError("stopped by the user")
    todo = [(arm, i, SEG_END[seg]) for arm, i in jobs()]
    with ProcessPoolExecutor(WORKERS) as ex:
        live = {ex.submit(_job, *a) for a in todo[:WORKERS]}
        nxt = len(live)
        while live:
            done, live = wait(live, return_when=FIRST_COMPLETED)
            for fu in done:
                print("finished", fu.result(), flush=True)      # a failure raises here: no new submissions
                if nxt < len(todo):
                    live.add(ex.submit(_job, *todo[nxt]))
                    nxt += 1
    if user_stopped():
        raise RuntimeError("stopped by the user")
    if not _done(SEG_END[seg]):
        raise RuntimeError(f"{seg} incomplete")


# ------------------------------------------------------------------ measures

def window_mean(run, col, win=WIN):
    """Mean of a saved-row column (every 100th state) over window (lo, hi] while the run is alive; None if none.
    Columns: 1 mean g, 2 mean b (help to those in bad standing), 9 population."""
    lo, hi = win
    rows = np.asarray(run["rows"])
    if not len(rows):
        return None
    m = (rows[:, 0] > lo) & (rows[:, 0] <= hi) & (rows[:, 9] > 0)
    if run["extinct_at"] >= 0:
        m &= rows[:, 0] < run["extinct_at"]
    return float(rows[m, col].mean()) if m.any() else None


def summarise(run, upto):
    r = RD.p2_summary(run, upto)
    r.update(mean_b=window_mean(run, 2), mean_g_win=window_mean(run, 1), census=window_mean(run, 9),
             mv=[float(x) for x in run["mv"]])
    return r


def sign_test_p(n_a_only, n_b_only):
    """One-sided exact sign test: P(X >= n_a_only) for X ~ Binomial(n_a_only + n_b_only, 1/2); 1.0 with no discordant
    pair."""
    n = n_a_only + n_b_only
    if n == 0:
        return 1.0
    return sum(comb(n, x) for x in range(n_a_only, n + 1)) / 2 ** n


def boot_paired(a, b, seed=BOOT_SEED):
    """95% interval of mean(a - b) over paired runs, resampling pairs (BOOT resamples)."""
    d0 = np.asarray(a, float) - np.asarray(b, float)
    rng = np.random.default_rng(seed)
    d = np.array([d0[rng.integers(0, len(d0), len(d0))].mean() for _ in range(BOOT)])
    return float(np.quantile(d, 0.025)), float(np.quantile(d, 0.975))


def unpaid_share(runs):
    due = sum(r["mv"][0] for r in runs)
    return 0.0 if due == 0.0 else sum(r["mv"][1] for r in runs) / due


def validity(S):
    """S: dict arm -> list of summaries. Invalid if more than EXT_MAX runs died out in an arm, or a charged arm left
    more than UNPAID_MAX of its charges unpaid."""
    ext = {a: sum(r["extinct"] for r in v) for a, v in S.items()}
    unp = {a: unpaid_share(v) for a, v in S.items()}
    bad = any(x > EXT_MAX for x in ext.values()) or any(unp[a] > UNPAID_MAX for a in S if ARMS[a] > 0)
    return dict(extinct=ext, unpaid=unp, invalid=bool(bad))


def verdicts(S, complete, user_stop):
    """C1 and C2 (PREREGISTRATION.md, 'Registered claims'). Pure function of its inputs (tests)."""
    v = validity(S)
    A0 = {r["i"]: r for r in S["A0"]}
    A1 = {r["i"]: r for r in S["A1"]}
    l0, l1 = sum(r["lasts"] for r in A0.values()), sum(r["lasts"] for r in A1.values())
    only0 = sum(A0[i]["lasts"] and not A1[i]["lasts"] for i in A0 if i in A1)
    only1 = sum(A1[i]["lasts"] and not A0[i]["lasts"] for i in A0 if i in A1)
    p = sign_test_p(only0, only1)
    pairs = [i for i in A0 if i in A1 and A0[i]["mean_b"] is not None and A1[i]["mean_b"] is not None]
    ci = boot_paired([A1[i]["mean_b"] for i in pairs], [A0[i]["mean_b"] for i in pairs]) if pairs else (None, None)
    if user_stop or not complete:
        c1 = c2 = "incomplete, no verdict"
    elif v["invalid"]:
        c1 = c2 = "invalid"
    else:
        c1 = "supported" if (l0 - l1 >= GAP_MIN and p < P_MAX) else "not supported"
        c2 = "supported" if ci[0] is not None and ci[0] > 0.0 else "not supported"
    return dict(C1=c1, C2=c2, lasts={a: sum(r["lasts"] for r in S[a]) for a in S}, gap=l0 - l1, only_A0=only0,
                only_A1=only1, sign_test_p=p, mean_b={a: (float(np.mean([r["mean_b"] for r in S[a]
                                                                          if r["mean_b"] is not None]))
                                                        if any(r["mean_b"] is not None for r in S[a]) else None)
                                                    for a in S},
                diff_b_A1_A0_ci=ci, n_pairs_b=len(pairs), **v)


def _summaries(upto):
    S = {}
    for arm in ARMS:
        L_ = []
        for i in range(P2_N):
            if not ckpt_path(arm, i).exists():
                continue
            run = load_run(arm, i, must_exist=True)
            r = summarise(run, RD.run_end(run, P2_STATES) if upto is None else upto)
            r.update(i=i, seed=P2_SEED0 + i, cpu_s=float(run["cpu_s"]))
            L_.append(r)
        S[arm] = L_
    return S


def stage_interim():
    """Registered interim check at state 100,000: hard failure (validity) only. Writes data/interim.json."""
    if not _done(SEG_END["seg1"]):
        raise RuntimeError("seg1 not complete")
    upto = SEG_END["seg1"] * BLOCK
    S = {}
    for arm in ARMS:
        L_ = []
        for i in range(P2_N):
            run = load_run(arm, i, must_exist=True)
            r = RD.p2_summary(run, upto)
            r.update(mv=[float(x) for x in run["mv"]], cpu_s=float(run["cpu_s"]))
            L_.append(r)
        S[arm] = L_
    v = validity(S)
    out = dict(state=upto, **v, below_floor_so_far={a: sum(r["first_fall"] is not None for r in S[a]) for a in S},
               cpu_h=sum(r["cpu_s"] for a in S for r in S[a]) / 3600, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "interim.json", out)
    print(json.dumps(out, indent=1))
    if v["invalid"]:
        raise SystemExit("interim check: invalid (registered kill rule); the run stops here")


def stage_analyse():
    user_stop = user_stopped()
    complete = _done(SEG_END["seg2"])
    if not user_stop and not complete:
        raise RuntimeError("analysis before the run is complete")
    S = _summaries(None if user_stop else P2_STATES)
    res = verdicts(S, complete, user_stop)
    first_fall = {a: [r["first_fall"] for r in S[a] if r["first_fall"] is not None] for a in S}
    out = dict(**res, first_fall=first_fall,
               census={a: float(np.mean([r["census"] for r in S[a] if r["census"] is not None])) for a in S},
               charges={a: dict(due=sum(r["mv"][0] for r in S[a]), refusals=sum(r["mv"][4] for r in S[a]),
                                 paid_later=sum(r["mv"][6] for r in S[a]), lost=sum(r["mv"][7] for r in S[a]),
                                 written_off=sum(r["mv"][8] for r in S[a])) for a in S},
               cpu_h=sum(r["cpu_s"] for a in S for r in S[a]) / 3600, p2_sources=RD.p2_sources(), runs=S,
               user_stop=user_stop, code_sha=code_sha(), commit=git_commit())
    _save_json(DATA / "analysis.json", out)
    print("C1:", out["C1"], " C2:", out["C2"])
    print(json.dumps({k: out[k] for k in ("lasts", "gap", "only_A0", "only_A1", "sign_test_p", "mean_b",
                                          "diff_b_A1_A0_ci", "extinct", "unpaid")}, indent=1))


def main(stage):
    check_inherited()
    if stage != "analyse" and user_stopped():
        raise SystemExit("stopped by the user (data/user_stop.json): only analyse may run")
    if stage == "seg1":
        run_seg("seg1")
    elif stage == "interim":
        stage_interim()
    elif stage == "seg2":
        if not (DATA / "interim.json").exists() or json.loads((DATA / "interim.json").read_text())["invalid"]:
            raise RuntimeError("seg2 needs a valid interim check")
        run_seg("seg2")
    elif stage == "analyse":
        stage_analyse()
    else:
        raise SystemExit(f"unknown stage {stage}")


if __name__ == "__main__":
    main(sys.argv[1])
