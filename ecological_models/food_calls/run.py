"""Run everything registered in PREREG.md (Part A, the kill rule, Part B) and write the verdicts.

    ./.conda/bin/python -m ecological_models.food_calls.run

No command-line parameters: the registered numbers are in `Plan` below. Output goes to `data/` next to this
file (`results.jsonl.gz`, `verdict_a.json`, `verdict.json`, `meta.json`); the run refuses to start if results
are already there.
"""
from __future__ import annotations

import gzip
import json
import math
import os
import platform
import random
import shutil
import sys
import time
from dataclasses import dataclass, replace
from multiprocessing import Pool
from multiprocessing import TimeoutError as PoolTimeout
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")

import numpy as np  # noqa: E402
from scipy.stats import fisher_exact  # noqa: E402

from ecological_models.food_calls.model import (  # noqa: E402
    Params,
    evolve,
    forage,
    mean_food,
    probe_gain,
    random_places,
    trial,
    uptake_by_type,
)

WORKERS = 10
KILL_HOURS = 6.0
OUT = Path(__file__).resolve().parent / "data"
BOOT_SEED = 20261213


@dataclass(frozen=True)
class Plan:
    """The registered numbers (PREREG.md). Tests use smaller plans."""

    base: Params = Params()
    paper_settings: tuple = ((0.05, 1.0), (0.05, 2.0), (0.05, 4.0), (0.05, 8.0),
                             (0.10, 1.0), (0.10, 2.0), (0.10, 4.0), (0.10, 8.0))  # (R, T)
    outside_settings: tuple = ((0.05, 16.0), (0.30, 2.0))  # rarely lost; not localised
    a1_callers: tuple = (2, 4, 8, 16, 32, 64, 128, 256)
    a1_reps: int = 200
    a1_level: float = 99.375  # interval level: 0.05 divided over the eight caller numbers of a setting
    a2_costs: tuple = (0.05, 0.10)
    a2_starts: tuple = (8, 64)
    a2_seeds: int = 20
    a2_generations: int = 300
    a2_window: int = 60
    keep_callers: float = 8.0  # A2: "keeps" if the windowed number of callers is at least this
    mixture_below: float = 460.0  # A2: a mixture has between keep_callers and this many callers
    b_cost: float = 0.10
    b_mu: float = 0.002
    b_seeds: int = 20
    b_generations: int = 600
    b_window: int = 100
    trials: int = 2000
    trial_horizon: int = 100
    trial_chunk: int = 50
    probe_generations: int = 100
    food_generations: int = 20
    n_boot: int = 10_000

    @property
    def settings(self) -> tuple:
        return self.paper_settings + self.outside_settings

    @property
    def need_a(self) -> int:
        return math.ceil(0.75 * self.a2_seeds)  # 15 of 20

    @property
    def need_b(self) -> int:
        return math.ceil(0.75 * self.b_seeds)  # 15 of 20


REGISTERED = Plan()

# Part B arms: name -> (real calls, newborns at the parent's place, start q)
EVO_ARMS = {"E1": (True, False, 1.0), "E2": (False, False, 1.0), "E3": (True, True, 1.0),
            "E4": (False, True, 1.0), "E5": (True, False, 0.0), "E6": (False, False, 0.0)}
# single-mutant trials: name -> (real calls, resident q, mutant q)
TRIAL_TYPES = {"never": (True, 1.0, 0.0), "half": (True, 1.0, 0.5), "marked_caller": (True, 1.0, 1.0),
               "never_control": (False, 1.0, 0.0), "half_control": (False, 1.0, 0.5),
               "marked_caller_control": (False, 1.0, 1.0),
               "caller": (True, 0.0, 1.0), "marked_never": (True, 0.0, 0.0)}
PLACEMENTS = ("random", "parent")
GAIN_KINDS = ("E1_final", "E3_final", "all_call", "rare_call")
FOOD_KINDS = ("all_call_no_cost", "none_call", "E1_final_after_cost")
PARTS = {"a1": 1, "a2": 2, "evo": 3, "trial": 4, "gain": 5, "food": 6}


def seed_of(part: str, cell: int, arm: int, s: int) -> int:
    """One seed per registered run; all below 900,000,000 (development seeds start there)."""
    assert 0 <= cell < 100 and 0 <= arm < 100 and 0 <= s < 10_000
    return PARTS[part] * 10**8 + cell * 10**6 + arm * 10**4 + s


# ---------------------------------------------------------------------------------------------
# Tasks


def tasks_a(plan: Plan) -> list[tuple]:
    todo = []
    for c in range(len(plan.paper_settings)):
        for a in range(len(plan.a1_callers)):
            for s in range(plan.a1_reps):
                todo.append(("a1", c, a, s))
    for c in range(len(plan.settings)):
        for ki in range(len(plan.a2_costs)):
            for si in range(len(plan.a2_starts)):
                for s in range(plan.a2_seeds):
                    todo.append(("a2", c, ki * len(plan.a2_starts) + si, s))
    return todo


def tasks_b1(plan: Plan) -> list[tuple]:
    todo = [("evo", 0, a, s) for a in range(len(EVO_ARMS)) for s in range(plan.b_seeds)]
    chunks = -(-plan.trials // plan.trial_chunk)
    todo += [("trial", pl, t, c) for pl in range(len(PLACEMENTS)) for t in range(len(TRIAL_TYPES))
             for c in range(chunks)]
    todo += [("gain", k, 0, s) for k in (2, 3) for s in range(plan.b_seeds)]
    todo += [("food", w, 0, s) for w in (0, 1) for s in range(plan.b_seeds)]
    return todo


def tasks_b2(plan: Plan) -> list[tuple]:
    """Tasks that need the final populations of E1 and E3."""
    return ([("gain", k, 0, s) for k in (0, 1) for s in range(plan.b_seeds)]
            + [("food", 2, 0, s) for s in range(plan.b_seeds)])


def setting_params(plan: Plan, c: int) -> Params:
    r, t = plan.settings[c]
    return replace(plan.base, radius=r, patch_life=t)


def b_params(plan: Plan, setting: tuple, real: bool = True, at_parent: bool = False, mu: float = 0.0,
             cost: float | None = None) -> Params:
    return replace(plan.base, radius=setting[0], patch_life=setting[1], directed=real,
                   newborn_at_parent=at_parent, mu=mu, cost=plan.b_cost if cost is None else cost)


def _one(job: tuple) -> dict:
    """Run one task. `job` = (plan, part, cell, arm, s, extra)."""
    plan, part, cell, arm, s, extra = job
    t0 = time.time()
    row = {"part": part, "cell": cell, "arm": arm, "s": s}
    if part == "a1":
        p = replace(setting_params(plan, cell), cost=0.0)
        n = plan.a1_callers[arm]
        row.update(R=p.radius, T=p.patch_life, n=n, **uptake_by_type(p, n, seed_of(part, cell, arm, s)))
    elif part == "a2":
        ki, si = divmod(arm, len(plan.a2_starts))
        p = replace(setting_params(plan, cell), cost=plan.a2_costs[ki])
        q0 = np.zeros(p.n)
        q0[: plan.a2_starts[si]] = 1.0
        r = evolve(p, q0, plan.a2_generations, seed_of(part, cell, arm, s))
        row.update(R=p.radius, T=p.patch_life, cost=p.cost, start=plan.a2_starts[si],
                   callers_window=float(r["sum_q"][-plan.a2_window:].mean()),
                   series=[int(round(v)) for v in r["sum_q"]])
    elif part == "evo":
        name = list(EVO_ARMS)[arm]
        real, at_parent, q_start = EVO_ARMS[name]
        p = b_params(plan, extra["setting"], real, at_parent, plan.b_mu)
        r = evolve(p, np.full(p.n, q_start), plan.b_generations, seed_of(part, cell, arm, s))
        w = plan.b_window
        row.update(name=name, mean_q_window=float(r["mean_q"][-w:].mean()), low_window=float(r["low"][-w:].mean()),
                   series=[round(float(v), 4) for v in r["mean_q"]], low_series=[round(float(v), 4) for v in r["low"]],
                   final_q=[float(v) for v in r["final_q"]], final_x=[float(v) for v in r["final_x"]],
                   final_y=[float(v) for v in r["final_y"]])
    elif part == "trial":
        name = list(TRIAL_TYPES)[arm]
        real, resident, mutant = TRIAL_TYPES[name]
        p = b_params(plan, extra["setting"], real, PLACEMENTS[cell] == "parent")
        lo = s * plan.trial_chunk
        hi = min(plan.trials, lo + plan.trial_chunk)
        out = [trial(p, resident, mutant, plan.trial_horizon, seed_of(part, cell, arm, i)) for i in range(lo, hi)]
        row.update(name=name, placement=PLACEMENTS[cell], first=lo, n=hi - lo,
                   lost=sum(o["outcome"] == "lost" for o in out), fixed=sum(o["outcome"] == "fixed" for o in out),
                   present=sum(o["outcome"] == "present" for o in out),
                   generations=[o["generations"] for o in out], final_marked=[o["final_marked"] for o in out])
    elif part == "gain":
        kind = GAIN_KINDS[cell]
        p = b_params(plan, extra["setting"])
        x0 = y0 = None
        if kind.endswith("final"):
            pop = np.array(extra["pop"])
            if kind == "E3_final":  # foragers at the places where they would start the next generation
                x0, y0 = np.array(extra["x"]), np.array(extra["y"])
        else:
            pop = np.full(p.n, 1.0 if kind == "all_call" else 0.0)
        r = probe_gain(p, pop, plan.probe_generations, seed_of(part, cell, arm, s), x0=x0, y0=y0)
        row.update(kind=kind, pop_mean_q=float(pop.mean()), **r)
    elif part == "food":
        kind = FOOD_KINDS[cell]
        if kind == "E1_final_after_cost":
            p, pop = b_params(plan, extra["setting"]), np.array(extra["pop"])
        else:
            p = b_params(plan, extra["setting"], cost=0.0)
            pop = np.full(p.n, 1.0 if kind == "all_call_no_cost" else 0.0)
        row.update(kind=kind, cost=p.cost, pop_mean_q=float(pop.mean()),
                   food=mean_food(p, pop, plan.food_generations, seed_of(part, cell, arm, s)))
    else:
        raise ValueError(part)
    row["secs"] = round(time.time() - t0, 2)
    return row


# ---------------------------------------------------------------------------------------------
# Statistics


def boot_interval(stat, arrays: list[np.ndarray], n_boot: int, paired: bool = True,
                  level: float = 95.0) -> tuple[float, float]:
    """Percentile interval of `stat(*arrays)` when the rows are resampled (together if `paired`)."""
    rng = np.random.default_rng(BOOT_SEED)
    vals = np.empty(n_boot)
    for b in range(n_boot):
        if paired:
            i = rng.integers(0, len(arrays[0]), len(arrays[0]))
            vals[b] = stat(*[a[i] for a in arrays])
        else:
            vals[b] = stat(*[a[rng.integers(0, len(a), len(a))] for a in arrays])
    if np.isnan(vals).all():
        return float("nan"), float("nan")
    tail = (100.0 - level) / 2.0
    lo, hi = np.nanpercentile(vals, [tail, 100.0 - tail])
    return float(lo), float(hi)


def _advantage(us: np.ndarray, un: np.ndarray) -> float:
    m = us.mean()
    return float((m - un.mean()) / m) if m > 0 else float("nan")


def _ratio(a: np.ndarray, b: np.ndarray) -> float:
    m = b.mean()
    return float(a.mean() / m) if m > 0 else float("nan")


def in_order(rows: list[dict]) -> list[dict]:
    """Rows in a fixed order, so that resampling does not depend on the order in which runs finished."""
    return sorted(rows, key=lambda r: (r["part"], r.get("placement", ""), r.get("name", ""), r.get("kind", ""),
                                       r.get("cell", 0), r.get("arm", 0), r.get("s", 0)))


# ---------------------------------------------------------------------------------------------
# Part A verdict


def judge_a(rows: list[dict], plan: Plan) -> dict:
    assert 0.10 in plan.a2_costs and 8 in plan.a2_starts and 64 in plan.a2_starts, \
        "the registered tests need k = 0.10 and the starts 8 and 64"
    rows = in_order(rows)
    n_paper = len(plan.paper_settings)
    a1 = {}
    for c in range(n_paper):
        r_, t_ = plan.paper_settings[c]
        share = math.pi * r_**2
        curve = []
        for a, n in enumerate(plan.a1_callers):
            sel = [r for r in rows if r["part"] == "a1" and r["cell"] == c and r["arm"] == a]
            us = np.array([r["u_callers"] for r in sel])
            un = np.array([r["u_never"] for r in sel])
            adv = _advantage(us, un) if len(sel) else float("nan")
            lo, hi = boot_interval(_advantage, [us, un], plan.n_boot, level=plan.a1_level) if len(sel) else (
                float("nan"), float("nan"))
            curve.append({"n": n, "reps": len(sel), "a": adv, "lo": lo, "hi": hi,
                          "u_callers_rel": float(us.mean() / share) if len(sel) else float("nan"),
                          "u_never_rel": float(un.mean() / share) if len(sel) else float("nan")})
        ok = [pt for pt in curve if not (math.isnan(pt["a"]) or math.isnan(pt["lo"]) or math.isnan(pt["hi"]))]
        complete = len(ok) == len(curve)
        peak = max(ok, key=lambda pt: pt["a"]) if ok else None
        first, last = curve[0], curve[-1]
        # P1: callers ahead only above a threshold number; P2: the lead shrinks with many callers
        p1 = bool(complete and peak["a"] >= 0.05 and peak["n"] != first["n"] and peak["lo"] > 0
                  and first["hi"] < peak["a"])
        p2 = bool(complete and peak["a"] > 0 and last["hi"] < 0.5 * peak["a"])
        a1[c] = {"R": r_, "T": t_, "curve": curve, "peak_a": peak["a"] if peak else float("nan"),
                 "peak_n": peak["n"] if peak else None, "P1": p1, "P2": p2}

    w = plan.a2_window
    a2 = {}
    for c in range(len(plan.settings)):
        r_, t_ = plan.settings[c]
        for ki, cost in enumerate(plan.a2_costs):
            for si, start in enumerate(plan.a2_starts):
                arm = ki * len(plan.a2_starts) + si
                sel = [r for r in rows if r["part"] == "a2" and r["cell"] == c and r["arm"] == arm]
                last = np.array([np.mean(r["series"][-w:]) for r in sel])
                before = np.array([np.mean(r["series"][-2 * w:-w]) for r in sel])
                kept = int((last >= plan.keep_callers).sum())
                lost = int((last < 1.0).sum())
                mixed = int(((last >= plan.keep_callers) & (last <= plan.mixture_below)).sum())
                med = float(np.median(last)) if len(sel) else float("nan")
                med_before = float(np.median(before)) if len(sel) else float("nan")
                steady = bool(len(sel) and med_before > 0 and abs(med - med_before) < 0.20 * med_before)
                full = len(sel) == plan.a2_seeds
                a2[f"{c}|{cost}|{start}"] = {
                    "R": r_, "T": t_, "cost": cost, "start": start, "seeds": len(sel), "kept_seeds": kept,
                    "lost_seeds": lost, "mixture_seeds": mixed, "median": med, "median_before": med_before,
                    "keeps": bool(full and kept >= plan.need_a), "loses": bool(full and lost >= plan.need_a),
                    "stable_mixture": bool(full and mixed >= plan.need_a and steady), "paper": c < n_paper}

    def cell(c: int, start: int) -> dict:
        return a2[f"{c}|{0.10}|{start}"]

    need_settings = math.ceil(0.75 * n_paper)  # 6 of 8
    p1_n = sum(a1[c]["P1"] for c in a1)
    p2_n = sum(a1[c]["P2"] for c in a1)
    p3_settings = []
    for c in range(n_paper):
        if not (cell(c, 8)["stable_mixture"] or cell(c, 64)["stable_mixture"]):
            continue
        if cell(c, 8)["keeps"] and cell(c, 64)["keeps"]:
            lo_, hi_ = sorted((cell(c, 8)["median"], cell(c, 64)["median"]))
            if not hi_ < 1.5 * lo_:
                continue
        p3_settings.append(c)
    outside = list(range(n_paper, len(plan.settings)))
    p4 = all(cell(c, 8)["loses"] and cell(c, 64)["loses"] for c in outside)
    kept8 = [c for c in range(n_paper) if cell(c, 8)["keeps"]]
    kept64 = [c for c in range(n_paper) if cell(c, 64)["keeps"]]

    def choose(cands: list[int], start: int) -> int:
        # highest median number of callers; ties: smaller T, then smaller R
        return min(cands, key=lambda c: (-cell(c, start)["median"], plan.settings[c][1], plan.settings[c][0]))

    if kept8:
        chosen, chosen_from = choose(kept8, 8), 8
    elif kept64:
        chosen, chosen_from = choose(kept64, 64), 64
    else:
        chosen, chosen_from = None, None
    crit = {
        "P1": {"met": p1_n >= need_settings, "settings": p1_n, "needed": need_settings},
        "P2": {"met": p2_n >= need_settings, "settings": p2_n, "needed": need_settings},
        "P3": {"met": bool(p3_settings), "settings": p3_settings},
        "P4": {"met": bool(p4), "outside": {str(c): {"from_8": cell(c, 8)["loses"], "from_64": cell(c, 64)["loses"]}
                                            for c in outside}},
    }
    expected = len(tasks_a(plan))
    got = sum(r["part"] in ("a1", "a2") for r in rows)
    all_present = got == expected
    return {"patterns_rebuilt": bool(all_present and all(v["met"] for v in crit.values())), "criteria": crit,
            "a1": a1, "a2": a2, "kept_settings_start8": kept8, "kept_settings_start64": kept64,
            "chosen_setting": None if chosen is None else list(plan.settings[chosen]), "chosen_index": chosen,
            "chosen_from_start": chosen_from, "kill": chosen is None, "runs_expected": expected,
            "runs_present": got, "all_present": all_present}


# ---------------------------------------------------------------------------------------------
# Part B verdict


def _count(vals: np.ndarray, test) -> int:
    return int(sum(bool(test(v)) for v in vals))


def judge_b(rows: list[dict], plan: Plan, va: dict) -> dict:
    rows = in_order(rows)
    need = plan.need_b
    evo = {name: sorted([r for r in rows if r["part"] == "evo" and r["name"] == name], key=lambda r: r["s"])
           for name in EVO_ARMS}
    mq = {k: np.array([r["mean_q_window"] for r in v], dtype=float) for k, v in evo.items()}
    low = {k: np.array([r["low_window"] for r in v], dtype=float) for k, v in evo.items()}
    # an arm is evaluated only if every seed is present with a finite measurement
    full = {k: bool(len(v) == plan.b_seeds and np.isfinite(mq[k]).all() and np.isfinite(low[k]).all())
            for k, v in evo.items()}
    arms = {k: {"seeds": len(mq[k]), "mean_q_median": float(np.median(mq[k])), "mean_q_min": float(mq[k].min()),
                "mean_q_max": float(mq[k].max()), "callers_median": float(np.median(mq[k]) * plan.base.n),
                "low_share_median": float(np.median(low[k]))} for k in evo if len(mq[k])}

    def kept_rule(arm: str, ref: str) -> dict:
        if not (full[arm] and full[ref]):
            return {"met": False, "evaluated": False}
        bar = max(0.05, 3.0 * float(np.median(mq[ref])))
        k = _count(mq[arm], lambda v: v >= bar)
        return {"met": k >= need, "evaluated": True, "seeds": k, "needed": need, "bar": bar}

    def lost_rule(arm: str) -> dict:
        if not full[arm]:
            return {"met": False, "evaluated": False}
        k = _count(mq[arm], lambda v: v < 0.05)
        return {"met": k >= need, "evaluated": True, "seeds": k, "needed": need}

    kept = kept_rule("E1", "E2")
    control = {"E2": lost_rule("E2"), "E4": lost_rule("E4")}
    control_met = control["E2"]["met"] and control["E4"]["met"]

    gain = {}
    for kind in GAIN_KINDS:
        sel = sorted([r for r in rows if r["part"] == "gain" and r["kind"] == kind], key=lambda r: r["s"])
        g = np.array([r["g"] if r["g"] is not None else float("nan") for r in sel], dtype=float)
        ok = g[~np.isnan(g)]
        evaluated = len(sel) == plan.b_seeds and len(ok) > 0
        mean = float(ok.mean()) if len(ok) else float("nan")
        lo, hi = boot_interval(lambda a: float(a.mean()), [ok], plan.n_boot) if len(ok) else (float("nan"),) * 2
        gain[kind] = {"populations": len(sel), "undefined": int(np.isnan(g).sum()), "evaluated": evaluated,
                      "skipped_generations": int(sum(r["skipped"] for r in sel)), "g": mean, "lo": lo, "hi": hi,
                      "pays": bool(evaluated and mean >= 0.01 and lo > 0),
                      "calling_pays": bool(evaluated and hi < 0)}

    food_vals = {kind: np.array([r["food"] for r in rows if r["part"] == "food" and r["kind"] == kind])
                 for kind in FOOD_KINDS}
    food = {kind: {"seeds": len(v), "mean": float(v.mean()) if len(v) else float("nan")}
            for kind, v in food_vals.items()}

    def food_ratio(top: str) -> dict:
        a, b = food_vals[top], food_vals["none_call"]
        if not (len(a) == plan.b_seeds and len(b) == plan.b_seeds):
            return {"met": False, "evaluated": False}
        ratio = _ratio(a, b)
        lo, hi = boot_interval(_ratio, [a, b], plan.n_boot, paired=False)
        return {"met": bool(ratio >= 1.10 and lo > 1.0), "evaluated": True, "ratio": ratio, "lo": lo, "hi": hi}

    more_food = food_ratio("E1_final_after_cost")
    food["after_cost_vs_none"] = more_food
    food["no_cost_all_call_vs_none"] = food_ratio("all_call_no_cost")

    trials = {}
    for pl in PLACEMENTS:
        for name in TRIAL_TYPES:
            sel = [r for r in rows if r["part"] == "trial" and r["placement"] == pl and r["name"] == name]
            n = sum(r["n"] for r in sel)
            lost = sum(r["lost"] for r in sel)
            fixed = sum(r["fixed"] for r in sel)
            present = sum(r["present"] for r in sel)
            trials[f"{pl}|{name}"] = {"trials": n, "complete": n == plan.trials, "lost": lost, "fixed": fixed,
                                      "present": present, "survives": fixed + present,
                                      "resolved_share": (lost + fixed) / n if n else float("nan")}

    min_neutral = 8 * plan.trials / 2000  # V1: neutral survivors needed for a "survives less often" test

    def fisher(key_a: str, key_b: str, alternative: str) -> dict:
        """One-sided Fisher exact test: does line `a` survive less (or more) often than line `b`?"""
        a, b = trials[key_a], trials[key_b]
        if not (a["complete"] and b["complete"]):
            return {"p": float("nan"), "evaluated": False, "valid": False}
        p = float(fisher_exact([[a["survives"], a["lost"]], [b["survives"], b["lost"]]], alternative=alternative)[1])
        valid = alternative == "greater" or b["survives"] >= min_neutral
        return {"p": p, "evaluated": True, "valid": bool(valid)}

    level2 = {}
    for pl, arm, ctrl, gkind in (("random", "E1", "E2", "E1_final"), ("parent", "E3", "E4", "E3_final")):
        neutral, neutral_c = f"{pl}|marked_caller", f"{pl}|marked_caller_control"
        out_never = fisher(f"{pl}|never", neutral, "less")
        out_half = fisher(f"{pl}|half", neutral, "less")
        valid = out_never["valid"] and out_half["valid"]
        two_a = bool(valid and out_never["p"] < 0.0125 and out_half["p"] < 0.0125)
        in_never = fisher(f"{pl}|never", neutral, "greater")
        in_half = fisher(f"{pl}|half", neutral, "greater")
        c_never = fisher(f"{pl}|never_control", neutral_c, "greater")
        c_half = fisher(f"{pl}|half_control", neutral_c, "greater")
        control_spread = bool(c_never["evaluated"] and c_half["evaluated"] and c_never["p"] < 0.0125
                              and c_half["p"] < 0.0125)
        k = int(((mq[arm] >= 0.90) & (low[arm] <= 0.10)).sum()) if full[arm] else 0
        two_b = bool(full[arm] and k >= need)
        met = bool(two_a and two_b and control[ctrl]["met"] and control_spread)
        runs_present = out_never["evaluated"] and out_half["evaluated"]  # V2: missing trials are "not met"
        if not (runs_present and two_b and control[ctrl]["met"] and control_spread):
            word = "not met"
        elif not valid:
            word = "cannot tell"  # V1: too few neutral survivors for the level 2a test
        else:
            word = "met" if met else "not met"
        level2[pl] = {"valid": bool(valid), "p_never_less": out_never["p"], "p_half_less": out_half["p"],
                      "level_2a": two_a, "p_never_more": in_never["p"], "p_half_more": in_half["p"],
                      "level_2b": two_b, "level_2b_seeds": k, "control_loses_calling": control[ctrl]["met"],
                      "p_never_more_control": c_never["p"], "p_half_more_control": c_half["p"],
                      "control_same_cheaters_spread": control_spread,
                      "cheating_pays_at_level_reached": gain[gkind]["pays"],
                      "level_2": met, "level_2_verdict": word, "with_dilemma": bool(met and gain[gkind]["pays"])}

    rare = {"rises_from_zero": {"E5_kept": kept_rule("E5", "E6"), "E6_low": lost_rule("E6")}}
    rare["rises_from_zero"]["met"] = bool(rare["rises_from_zero"]["E5_kept"]["met"]
                                          and rare["rises_from_zero"]["E6_low"]["met"])
    for pl in PLACEMENTS:
        more = fisher(f"{pl}|caller", f"{pl}|marked_never", "greater")
        less = fisher(f"{pl}|caller", f"{pl}|marked_never", "less")
        rare[f"single_caller_{pl}"] = {
            "p_more": more["p"], "survives_more_often": bool(more["evaluated"] and more["p"] < 0.025),
            "p_less": less["p"], "less_valid": less["valid"],
            "survives_less_often": bool(less["valid"] and less["p"] < 0.025)}

    # V2: every arm, trial row, gain kind and food kind has all its runs (identities are checked by the runner)
    all_present = bool(all(len(v) == plan.b_seeds for v in evo.values())
                       and all(tr["complete"] for tr in trials.values())
                       and all(gain[k]["populations"] == plan.b_seeds for k in GAIN_KINDS)
                       and all(len(food_vals[k]) == plan.b_seeds for k in FOOD_KINDS))
    return {
        "setting": va["chosen_setting"], "setting_from_start": va["chosen_from_start"],
        "screen_passes": bool(va["patterns_rebuilt"] and kept["met"] and control_met),
        "patterns_rebuilt": va["patterns_rebuilt"], "kept": kept, "control_loses": control,
        "control_loses_met": bool(control_met),
        "cheating_pays_when_all_call": gain["all_call"]["pays"],
        "cheating_pays_at_level_reached": gain["E1_final"]["pays"],
        "more_food": more_food, "food": food, "gain": gain, "level_2": level2, "rare_caller": rare, "arms": arms,
        "trials": trials, "level_1": "not tested (PREREG.md, What is not tested)",
        "V2_all_present": all_present,
    }


# ---------------------------------------------------------------------------------------------
# Running


def _run_stage(pool, jobs: list[tuple], fh, rows: list[dict], t0: float, kill_hours: float, label: str) -> None:
    """Run `jobs`, appending each row to `fh` and `rows`. Raises TimeoutError once `kill_hours` have passed since
    `t0`, also while waiting for a task."""
    random.Random(12345).shuffle(jobs)
    it = pool.imap_unordered(_one, jobs, chunksize=1)
    for i in range(1, len(jobs) + 1):
        left = kill_hours * 3600 - (time.time() - t0)
        try:
            if left <= 0:
                raise PoolTimeout
            r = it.next(timeout=left)
        except PoolTimeout:
            pool.terminate()
            raise TimeoutError(f"stopped after {kill_hours} h (kill rule), in {label}") from None
        fh.write(json.dumps(r) + "\n")
        fh.flush()
        rows.append(r)
        if i % 200 == 0 or i == len(jobs):
            print(f"{label}: {i}/{len(jobs)} tasks, {(time.time() - t0) / 60:.1f} min since start", flush=True)


def ids_complete(rows: list[dict], todo: list[tuple]) -> bool:
    """Every task of `todo` is present exactly once among `rows` (and nothing else of those parts)."""
    parts = {t[0] for t in todo}
    got = sorted((r["part"], r["cell"], r["arm"], r["s"]) for r in rows if r["part"] in parts)
    return got == sorted(todo)


def run_pipeline(plan: Plan, out: Path, workers: int, kill_hours: float = KILL_HOURS) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    for name in ("results.jsonl", "results.jsonl.gz", "verdict_a.json", "verdict.json"):
        if (out / name).exists():
            raise FileExistsError(f"{out / name} exists: results are not overwritten")
    meta = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "python": sys.version, "platform": platform.platform(),
            "workers": workers, "numpy": np.__version__}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    p = replace(plan.base, n=min(plan.base.n, 16), gen_time=plan.base.dt * 2)  # compile before the pool starts
    forage(p, np.zeros(p.n), *random_places(np.random.default_rng(0), p.n), 0)
    t0 = time.time()
    rows: list[dict] = []
    va = None
    with Pool(workers) as pool, open(out / "results.jsonl", "w") as fh:
        try:
            todo_a = tasks_a(plan)
            _run_stage(pool, [(plan, *t, None) for t in todo_a], fh, rows, t0, kill_hours, "Part A")
            va = judge_a(rows, plan)
            va["ids_complete"] = ids_complete(rows, todo_a)
            va["patterns_rebuilt"] = bool(va["patterns_rebuilt"] and va["ids_complete"])
            va["minutes"] = (time.time() - t0) / 60
            (out / "verdict_a.json").write_text(json.dumps(va, indent=1))
            print(json.dumps({"patterns_rebuilt": va["patterns_rebuilt"], "criteria": va["criteria"],
                              "chosen_setting": va["chosen_setting"], "chosen_from_start": va["chosen_from_start"],
                              "kill": va["kill"]}, indent=1), flush=True)
            if va["kill"]:
                verdict = {"part_b_run": False, "screen_passes": False, "patterns_rebuilt": va["patterns_rebuilt"],
                           "reason": "kill rule: no paper setting keeps callers from either start"}
            else:
                setting = tuple(va["chosen_setting"])
                todo_b = tasks_b1(plan)
                _run_stage(pool, [(plan, *t, {"setting": setting}) for t in todo_b], fh, rows, t0, kill_hours,
                           "Part B1")
                finals = {(r["name"], r["s"]): r for r in rows if r["part"] == "evo"}
                jobs = []
                for t in tasks_b2(plan):
                    src = finals[("E3" if (t[0], t[1]) == ("gain", 1) else "E1", t[3])]
                    jobs.append((plan, *t, {"setting": setting, "pop": src["final_q"], "x": src["final_x"],
                                            "y": src["final_y"]}))
                _run_stage(pool, jobs, fh, rows, t0, kill_hours, "Part B2")
                verdict = judge_b(rows, plan, va)
                verdict["part_b_run"] = True
                verdict["V2_all_present"] = bool(verdict["V2_all_present"]
                                                 and ids_complete(rows, todo_b + tasks_b2(plan)))
                if not verdict["V2_all_present"]:
                    verdict["screen_passes"] = False
        except TimeoutError as err:  # the 6-hour rule: only complete parts are judged, the screen is not passed
            print(str(err), flush=True)
            verdict = {"stopped_by_time_limit": True, "reason": str(err), "screen_passes": False,
                       "part_a_complete": va is not None, "part_b_run": "incomplete" if va is not None else False,
                       "patterns_rebuilt": bool(va and va["patterns_rebuilt"])}
    verdict["minutes"] = (time.time() - t0) / 60
    (out / "verdict.json").write_text(json.dumps(verdict, indent=1))
    with open(out / "results.jsonl", "rb") as src, gzip.open(out / "results.jsonl.gz", "wb") as dst:
        shutil.copyfileobj(src, dst)
    (out / "results.jsonl").unlink()
    meta["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    return verdict


def main() -> None:
    v = run_pipeline(REGISTERED, OUT, WORKERS)
    short = {k: v[k] for k in ("part_b_run", "screen_passes", "patterns_rebuilt", "kept", "control_loses",
                               "cheating_pays_when_all_call", "cheating_pays_at_level_reached", "more_food",
                               "level_2", "rare_caller", "V2_all_present", "stopped_by_time_limit", "reason",
                               "minutes") if k in v}
    print(json.dumps(short, indent=1))


if __name__ == "__main__":
    main()
