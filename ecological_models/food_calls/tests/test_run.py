"""Tasks, seeds and verdict rules of the food-calls runner, on made-up rows and on a tiny end-to-end run."""
import gzip
import json
import math
from dataclasses import replace

import pytest

from ecological_models.food_calls.model import Params
from ecological_models.food_calls.run import (
    EVO_ARMS,
    FOOD_KINDS,
    GAIN_KINDS,
    PLACEMENTS,
    REGISTERED,
    TRIAL_TYPES,
    Plan,
    boot_interval,
    ids_complete,
    judge_a,
    judge_b,
    run_pipeline,
    seed_of,
    tasks_a,
    tasks_b1,
    tasks_b2,
)

import numpy as np


def test_registered_numbers_match_the_prereg():
    p = REGISTERED
    assert p.base == Params()
    assert (p.base.n, p.base.dt, p.base.gen_time, p.base.turn_sd, p.base.hear_factor, p.base.max_heard) == (
        512, 0.01, 16.0, 0.2, 3.0, 32)
    assert len(p.paper_settings) == 8 and p.outside_settings == ((0.05, 16.0), (0.30, 2.0))
    assert p.a1_callers == (2, 4, 8, 16, 32, 64, 128, 256) and p.a1_reps == 200 and p.a1_level == 99.375
    assert (p.a2_costs, p.a2_starts, p.a2_seeds, p.a2_generations, p.a2_window) == ((0.05, 0.10), (8, 64), 20, 300, 60)
    assert (p.b_cost, p.b_mu, p.b_seeds, p.b_generations, p.b_window) == (0.10, 0.002, 20, 600, 100)
    assert (p.trials, p.trial_horizon, p.probe_generations, p.food_generations, p.n_boot) == (2000, 100, 100, 20, 10_000)
    assert (p.need_a, p.need_b) == (15, 15)
    assert len(tasks_a(p)) == 8 * 8 * 200 + 10 * 2 * 2 * 20
    assert len(tasks_b1(p)) == 6 * 20 + 2 * 8 * 40 + 2 * 20 + 2 * 20
    assert len(tasks_b2(p)) == 2 * 20 + 20
    assert list(EVO_ARMS) == ["E1", "E2", "E3", "E4", "E5", "E6"] and len(TRIAL_TYPES) == 8


def test_seeds_are_unique_and_below_the_development_range():
    p = REGISTERED
    seeds = [seed_of(*t) for t in tasks_a(p)]
    seeds += [seed_of(*t) for t in tasks_b1(p) + tasks_b2(p) if t[0] != "trial"]
    seeds += [seed_of("trial", pl, ty, i) for pl in range(2) for ty in range(len(TRIAL_TYPES)) for i in range(p.trials)]
    assert len(seeds) == len(set(seeds)) and max(seeds) < 900_000_000
    with pytest.raises(AssertionError):
        seed_of("a1", 0, 0, 10_000)


def test_boot_interval():
    a = np.arange(100.0)
    lo, hi = boot_interval(lambda v: float(v.mean()), [a], 2000)
    assert lo < 49.5 < hi and hi - lo < 15
    lo2, hi2 = boot_interval(lambda v: float(v.mean()), [a], 2000, level=99.375)
    assert lo2 < lo and hi2 > hi
    assert boot_interval(lambda v: float("nan"), [a], 10) != boot_interval(lambda v: 1.0, [a], 10)


# ---------------------------------------------------------------------------------------------
# Part A on made-up rows

SMALL_A = replace(REGISTERED, a1_reps=6, a2_seeds=4, a2_generations=8, a2_window=2, n_boot=300)


def hump(c, n):
    """Equal at n = 2, callers twice as well at n = 16, nearly equal at n = 256."""
    return {2: (1.0, 1.0), 4: (1.2, 1.0), 8: (1.5, 1.0), 16: (2.0, 1.0), 32: (1.6, 1.0), 64: (1.3, 1.0),
            128: (1.1, 1.0), 256: (1.05, 1.0)}[n]


def mixture_in_setting_0(c, cost, start, s):
    if c == 0:
        return [100.0 if start == 8 else 110.0] * 8
    return [0.0] * 8


def a_rows(plan, curve=hump, series=mixture_in_setting_0):
    rows = []
    for part, c, arm, s in tasks_a(plan):
        if part == "a1":
            us, un = curve(c, plan.a1_callers[arm])
            jit = 1.0 + 0.001 * s
            rows.append({"part": "a1", "cell": c, "arm": arm, "s": s, "u_callers": us * jit, "u_never": un * jit})
        else:
            ki, si = divmod(arm, len(plan.a2_starts))
            rows.append({"part": "a2", "cell": c, "arm": arm, "s": s,
                         "series": series(c, plan.a2_costs[ki], plan.a2_starts[si], s)})
    return rows


def test_part_a_all_patterns_met():
    v = judge_a(a_rows(SMALL_A), SMALL_A)
    assert v["all_present"] and v["patterns_rebuilt"] and not v["kill"]
    assert all(v["criteria"][k]["met"] for k in ("P1", "P2", "P3", "P4"))
    assert v["criteria"]["P1"]["settings"] == 8 and v["criteria"]["P3"]["settings"] == [0]
    assert v["chosen_setting"] == [0.05, 1.0] and v["chosen_from_start"] == 8
    assert v["a1"][0]["peak_n"] == 16 and v["a1"][0]["peak_a"] == pytest.approx(0.5)
    assert v["a2"]["0|0.1|8"]["stable_mixture"] and v["a2"]["8|0.1|8"]["loses"]


def test_part_a_p1_and_p2_need_a_threshold_and_a_decline():
    flat = judge_a(a_rows(SMALL_A, curve=lambda c, n: (2.0, 1.0)), SMALL_A)
    assert not flat["criteria"]["P1"]["met"] and not flat["criteria"]["P2"]["met"]  # peak at n = 2, no decline
    small = judge_a(a_rows(SMALL_A, curve=lambda c, n: (1.0, 1.0) if n == 2 else (1.03, 1.0)), SMALL_A)
    assert not small["criteria"]["P1"]["met"]  # peak below 0.05
    rising = judge_a(a_rows(SMALL_A, curve=lambda c, n: (1.0 + n / 256.0, 1.0)), SMALL_A)
    assert rising["criteria"]["P1"]["met"] and not rising["criteria"]["P2"]["met"]
    six = judge_a(a_rows(SMALL_A, curve=lambda c, n: hump(c, n) if c < 6 else (1.0, 1.0)), SMALL_A)
    five = judge_a(a_rows(SMALL_A, curve=lambda c, n: hump(c, n) if c < 5 else (1.0, 1.0)), SMALL_A)
    assert six["criteria"]["P1"]["met"] and six["criteria"]["P2"]["met"]
    assert not five["criteria"]["P1"]["met"] and not five["criteria"]["P2"]["met"]
    assert not five["patterns_rebuilt"]


def test_part_a_p3_wants_a_steady_mixture_in_single_seeds():
    def drifting(c, cost, start, s):  # still falling: 200 two windows ago... 100 now
        return ([300.0] * 4 + [200.0] * 2 + [100.0] * 2) if c == 0 else [0.0] * 8

    def fixed(c, cost, start, s):
        return [512.0] * 8 if c == 0 else [0.0] * 8

    def split(c, cost, start, s):  # half the seeds lose callers, half fix them: no seed is a mixture
        return [512.0 if s % 2 else 0.0] * 8 if c == 0 else [0.0] * 8

    def far_apart(c, cost, start, s):
        return [100.0 if start == 8 else 300.0] * 8 if c == 0 else [0.0] * 8

    def only_from_64(c, cost, start, s):
        return [100.0] * 8 if (c == 2 and start == 64) else [0.0] * 8

    for series in (drifting, fixed, split, far_apart):
        v = judge_a(a_rows(SMALL_A, series=series), SMALL_A)
        assert not v["criteria"]["P3"]["met"] and not v["patterns_rebuilt"], series.__name__
    v = judge_a(a_rows(SMALL_A, series=only_from_64), SMALL_A)
    assert v["criteria"]["P3"]["met"] and v["criteria"]["P3"]["settings"] == [2]
    assert v["chosen_setting"] == [0.05, 4.0] and v["chosen_from_start"] == 64 and not v["kill"]


def test_part_a_p4_wants_loss_in_both_outside_settings_from_both_starts():
    def kept_outside_from_64(c, cost, start, s):
        if c == 9 and start == 64:
            return [50.0] * 8
        return mixture_in_setting_0(c, cost, start, s)

    v = judge_a(a_rows(SMALL_A, series=kept_outside_from_64), SMALL_A)
    assert not v["criteria"]["P4"]["met"] and v["criteria"]["P4"]["outside"]["9"] == {"from_8": True, "from_64": False}
    assert v["chosen_setting"] == [0.05, 1.0]  # outside settings are never chosen


def test_part_a_choice_ties_and_kill():
    def tie_t(c, cost, start, s):  # settings 1 (R .05, T 2) and 4 (R .10, T 1) equal: smaller T wins
        return [100.0] * 8 if c in (1, 4) else [0.0] * 8

    def tie_r(c, cost, start, s):  # settings 0 (R .05, T 1) and 4 (R .10, T 1) equal: smaller R wins
        return [100.0] * 8 if c in (0, 4) else [0.0] * 8

    def highest(c, cost, start, s):
        return [{3: 150.0, 0: 100.0}.get(c, 0.0)] * 8

    assert judge_a(a_rows(SMALL_A, series=tie_t), SMALL_A)["chosen_setting"] == [0.10, 1.0]
    assert judge_a(a_rows(SMALL_A, series=tie_r), SMALL_A)["chosen_setting"] == [0.05, 1.0]
    assert judge_a(a_rows(SMALL_A, series=highest), SMALL_A)["chosen_setting"] == [0.05, 8.0]
    dead = judge_a(a_rows(SMALL_A, series=lambda c, cost, start, s: [0.0] * 8), SMALL_A)
    assert dead["kill"] and dead["chosen_setting"] is None and not dead["patterns_rebuilt"]
    low_cost_only = judge_a(a_rows(SMALL_A, series=lambda c, cost, start, s: [100.0 if cost == 0.05 else 0.0] * 8),
                            SMALL_A)
    assert low_cost_only["kill"]  # only k = 0.10 counts


def test_verdicts_do_not_depend_on_the_order_of_rows():
    import random

    def noisy(c, n):
        return hump(c, n)

    rows = a_rows(SMALL_A, curve=noisy)
    for r in rows:
        if r["part"] == "a1":
            r["u_callers"] *= 1.0 + 0.3 * math.sin(7 * r["s"] + r["arm"])
    back = rows[::-1]
    mixed = rows[:]
    random.Random(1).shuffle(mixed)
    assert judge_a(rows, SMALL_A) == judge_a(back, SMALL_A) == judge_a(mixed, SMALL_A)
    brows = b_rows(SMALL_B)
    bmixed = brows[:]
    random.Random(2).shuffle(bmixed)
    assert judge_b(brows, SMALL_B, VA) == judge_b(bmixed, SMALL_B, VA)


def test_part_a_missing_runs():
    rows = a_rows(SMALL_A)[:-1]
    v = judge_a(rows, SMALL_A)
    assert not v["all_present"] and not v["patterns_rebuilt"]


# ---------------------------------------------------------------------------------------------
# Part B on made-up rows

SMALL_B = replace(REGISTERED, n_boot=400)
VA = {"chosen_setting": [0.05, 1.0], "chosen_from_start": 8, "patterns_rebuilt": True}


def b_rows(plan, mq=None, low=None, survives=None, g=None, food=None, drop=None):
    mq = {"E1": 0.9, "E2": 0.01, "E3": 0.9, "E4": 0.01, "E5": 0.9, "E6": 0.01, **(mq or {})}
    low = {"E1": 0.05, "E2": 0.99, "E3": 0.05, "E4": 0.99, "E5": 0.05, "E6": 0.99, **(low or {})}
    survives = {"never": 0, "half": 0, "marked_caller": 30, "never_control": 300, "half_control": 150,
                "marked_caller_control": 30, "caller": 0, "marked_never": 20, **(survives or {})}
    g = {"E1_final": 0.05, "E3_final": 0.05, "all_call": 0.10, "rare_call": -0.10, **(g or {})}
    food = {"all_call_no_cost": 0.30, "none_call": 0.01, "E1_final_after_cost": 0.25, **(food or {})}
    rows = []
    for name in EVO_ARMS:
        for s in range(plan.b_seeds):
            rows.append({"part": "evo", "name": name, "s": s, "mean_q_window": mq[name], "low_window": low[name]})
    for pl in PLACEMENTS:
        for name in TRIAL_TYPES:
            k = survives.get(f"{pl}|{name}", survives[name])
            rows.append({"part": "trial", "placement": pl, "name": name, "n": plan.trials, "lost": plan.trials - k,
                         "fixed": 0, "present": k})
    for kind in GAIN_KINDS:
        for s in range(plan.b_seeds):
            rows.append({"part": "gain", "kind": kind, "s": s, "g": g[kind] + 0.001 * (s % 3 - 1), "skipped": 0})
    for kind in FOOD_KINDS:
        for s in range(plan.b_seeds):
            rows.append({"part": "food", "kind": kind, "s": s, "food": food[kind] * (1 + 0.01 * (s % 3 - 1))})
    if drop:
        rows = [r for r in rows if not drop(r)]
    return rows


def test_part_b_everything_met():
    v = judge_b(b_rows(SMALL_B), SMALL_B, VA)
    assert v["screen_passes"] and v["kept"]["met"] and v["control_loses_met"] and v["V2_all_present"]
    assert v["cheating_pays_when_all_call"] and v["cheating_pays_at_level_reached"]
    assert v["more_food"]["met"] and v["more_food"]["ratio"] == pytest.approx(25.0, rel=0.02)
    for pl in PLACEMENTS:
        assert v["level_2"][pl]["level_2"] and v["level_2"][pl]["with_dilemma"]
        assert v["level_2"][pl]["level_2_verdict"] == "met"
        assert v["rare_caller"][f"single_caller_{pl}"]["survives_less_often"]
    assert v["rare_caller"]["rises_from_zero"]["met"]
    assert not v["gain"]["rare_call"]["pays"] and v["gain"]["rare_call"]["calling_pays"]
    assert not judge_b(b_rows(SMALL_B), SMALL_B, {**VA, "patterns_rebuilt": False})["screen_passes"]


def test_part_b_a_kept_minority_is_not_level_2():
    v = judge_b(b_rows(SMALL_B, mq={"E1": 0.10, "E3": 0.10}, low={"E1": 0.9, "E3": 0.9}), SMALL_B, VA)
    assert v["kept"]["met"] and v["screen_passes"]
    assert not v["level_2"]["random"]["level_2b"] and not v["level_2"]["random"]["level_2"]
    half = judge_b(b_rows(SMALL_B, mq={"E1": 0.5}, low={"E1": 0.0}), SMALL_B, VA)
    assert not half["level_2"]["random"]["level_2b"]  # a population of half-callers is not "calling common"
    assert half["level_2"]["random"]["level_2_verdict"] == "not met" and half["level_2"]["parent"]["level_2"]
    # three in four full callers with one in four never-callers is not a population of callers either
    part = judge_b(b_rows(SMALL_B, mq={"E1": 0.75}, low={"E1": 0.25}), SMALL_B, VA)
    assert not part["level_2"]["random"]["level_2b"]
    edge = judge_b(b_rows(SMALL_B, mq={"E1": 0.90}, low={"E1": 0.10}), SMALL_B, VA)
    assert edge["level_2"]["random"]["level_2b"]


def test_part_b_kept_and_control_bars():
    assert not judge_b(b_rows(SMALL_B, mq={"E1": 0.04}), SMALL_B, VA)["kept"]["met"]
    v = judge_b(b_rows(SMALL_B, mq={"E1": 0.10, "E2": 0.04}), SMALL_B, VA)  # three times the control is 0.12
    assert not v["kept"]["met"] and v["kept"]["bar"] == pytest.approx(0.12) and v["control_loses"]["E2"]["met"]
    v = judge_b(b_rows(SMALL_B, mq={"E4": 0.06}), SMALL_B, VA)
    assert not v["control_loses_met"] and not v["screen_passes"]
    assert v["level_2"]["random"]["level_2"] and not v["level_2"]["parent"]["level_2"]
    v = judge_b(b_rows(SMALL_B, mq={"E5": 0.0}), SMALL_B, VA)
    assert not v["rare_caller"]["rises_from_zero"]["met"]


def test_part_b_trials_decide_level_2a_and_the_control():
    v = judge_b(b_rows(SMALL_B, survives={"random|never": 120}), SMALL_B, VA)
    r = v["level_2"]["random"]
    assert not r["level_2a"] and not r["level_2"] and r["p_never_more"] < 0.001 and v["level_2"]["parent"]["level_2"]
    v = judge_b(b_rows(SMALL_B, survives={"marked_caller": 7}), SMALL_B, VA)  # too few neutral survivors
    assert not v["level_2"]["random"]["valid"] and not v["level_2"]["random"]["level_2a"]
    assert v["level_2"]["random"]["level_2_verdict"] == "cannot tell" and not v["level_2"]["random"]["level_2"]
    v = judge_b(b_rows(SMALL_B, survives={"marked_caller": 7}, mq={"E1": 0.2, "E3": 0.2}), SMALL_B, VA)
    assert v["level_2"]["random"]["level_2_verdict"] == "not met"  # 2b fails, whatever the trials show
    v = judge_b(b_rows(SMALL_B, survives={"marked_caller": 8}), SMALL_B, VA)
    assert v["level_2"]["random"]["valid"] and v["level_2"]["random"]["level_2a"]
    v = judge_b(b_rows(SMALL_B, survives={"parent|half_control": 30}), SMALL_B, VA)
    assert not v["level_2"]["parent"]["control_same_cheaters_spread"] and not v["level_2"]["parent"]["level_2"]
    assert v["level_2"]["random"]["level_2"]
    v = judge_b(b_rows(SMALL_B, survives={"caller": 80}), SMALL_B, VA)
    assert v["rare_caller"]["single_caller_random"]["survives_more_often"]
    assert not v["rare_caller"]["single_caller_random"]["survives_less_often"]


def test_part_b_gain_and_food_bars():
    v = judge_b(b_rows(SMALL_B, g={"E1_final": 0.005}), SMALL_B, VA)
    assert not v["cheating_pays_at_level_reached"] and v["level_2"]["random"]["level_2"]
    assert not v["level_2"]["random"]["with_dilemma"] and v["level_2"]["parent"]["with_dilemma"]
    rows = b_rows(SMALL_B)
    for r in rows:  # a wide spread around a positive mean: the interval reaches below 0
        if r["part"] == "gain" and r["kind"] == "all_call":
            r["g"] = 0.5 if r["s"] < 2 else -0.03
    assert not judge_b(rows, SMALL_B, VA)["cheating_pays_when_all_call"]
    for r in rows:
        if r["part"] == "gain" and r["kind"] == "all_call":
            r["g"] = float("nan") if r["s"] == 0 else 0.1
    v = judge_b(rows, SMALL_B, VA)
    assert v["gain"]["all_call"]["undefined"] == 1 and v["cheating_pays_when_all_call"]
    v = judge_b(b_rows(SMALL_B, food={"E1_final_after_cost": 0.0105}), SMALL_B, VA)
    assert not v["more_food"]["met"] and v["food"]["no_cost_all_call_vs_none"]["met"]


def test_part_b_a_value_that_is_not_a_number_is_not_evaluated():
    rows = b_rows(SMALL_B, mq={"E1": 0.10})
    for r in rows:
        if r["part"] == "evo" and r["name"] == "E2" and r["s"] == 0:
            r["mean_q_window"] = float("nan")
    v = judge_b(rows, SMALL_B, VA)
    assert not v["kept"]["met"] and not v["kept"]["evaluated"] and not v["control_loses"]["E2"]["met"]
    assert not v["screen_passes"] and not v["level_2"]["random"]["level_2"]


def test_part_b_missing_runs_are_not_evaluated():
    v = judge_b(b_rows(SMALL_B, drop=lambda r: r["part"] == "evo" and r["name"] == "E2" and r["s"] == 0), SMALL_B, VA)
    assert not v["V2_all_present"] and not v["kept"]["met"] and not v["screen_passes"]
    assert not v["level_2"]["random"]["level_2"] and v["level_2"]["parent"]["level_2"]
    v = judge_b(b_rows(SMALL_B, drop=lambda r: r["part"] == "trial" and r["name"] == "half"), SMALL_B, VA)
    assert not v["level_2"]["random"]["level_2a"] and math.isnan(v["level_2"]["random"]["p_half_less"])
    assert v["level_2"]["random"]["level_2_verdict"] == "not met"  # missing runs are not "cannot tell"
    v = judge_b(b_rows(SMALL_B, drop=lambda r: r["part"] == "food" and r["kind"] == "none_call" and r["s"] == 3),
                SMALL_B, VA)
    assert not v["more_food"]["met"] and not v["more_food"]["evaluated"]


# ---------------------------------------------------------------------------------------------
# Tiny end-to-end run

TINY = Plan(base=Params(n=24, gen_time=0.4), a1_callers=(2, 4, 8), a1_reps=2, a2_seeds=2, a2_generations=6,
            a2_window=2, keep_callers=0.0, b_seeds=2, b_generations=6, b_window=2, trials=4, trial_horizon=3,
            trial_chunk=2, probe_generations=2, food_generations=2, n_boot=50)


def test_tiny_pipeline(tmp_path):
    out = tmp_path / "data"
    v = run_pipeline(TINY, out, 2)
    assert v["part_b_run"] and v["V2_all_present"]
    va = json.loads((out / "verdict_a.json").read_text())
    assert va["all_present"] and va["chosen_setting"] is not None
    assert json.loads((out / "verdict.json").read_text())["setting"] == va["chosen_setting"]
    with gzip.open(out / "results.jsonl.gz", "rt") as fh:
        rows = [json.loads(line) for line in fh]
    assert len(rows) == len(tasks_a(TINY)) + len(tasks_b1(TINY)) + len(tasks_b2(TINY))
    assert not (out / "results.jsonl").exists()
    trials = [r for r in rows if r["part"] == "trial"]
    assert sum(r["n"] for r in trials) == 2 * len(TRIAL_TYPES) * TINY.trials
    assert {r["name"] for r in trials} == set(TRIAL_TYPES)
    e3 = [r for r in rows if r["part"] == "gain" and r["kind"] == "E3_final"]
    assert len(e3) == 2 and all(len(r) for r in e3)
    evo = [r for r in rows if r["part"] == "evo"]
    assert all(len(r["final_q"]) == 24 and len(r["final_x"]) == 24 and len(r["series"]) == 6 for r in evo)
    with pytest.raises(FileExistsError):
        run_pipeline(TINY, out, 2)


def test_tiny_pipeline_is_reproducible_with_another_number_of_workers(tmp_path):
    v1 = run_pipeline(TINY, tmp_path / "a", 1)
    v3 = run_pipeline(TINY, tmp_path / "b", 3)
    v1.pop("minutes"), v3.pop("minutes")
    assert json.dumps(v1, sort_keys=True) == json.dumps(v3, sort_keys=True)

    def rows(d):
        with gzip.open(d / "results.jsonl.gz", "rt") as fh:
            got = [json.loads(line) for line in fh]
        for r in got:
            r.pop("secs")
        return sorted(json.dumps(r, sort_keys=True) for r in got)

    assert rows(tmp_path / "a") == rows(tmp_path / "b")


def test_time_limit_writes_a_failed_screen(tmp_path):
    v = run_pipeline(TINY, tmp_path / "data", 2, kill_hours=0.0)
    assert v["stopped_by_time_limit"] and not v["screen_passes"] and not v["part_a_complete"]
    assert json.loads((tmp_path / "data" / "verdict.json").read_text())["stopped_by_time_limit"]
    assert (tmp_path / "data" / "results.jsonl.gz").exists() and not (tmp_path / "data" / "verdict_a.json").exists()


def test_ids_complete():
    todo = tasks_a(TINY)
    rows = [{"part": t[0], "cell": t[1], "arm": t[2], "s": t[3]} for t in todo]
    assert ids_complete(rows, todo)
    assert not ids_complete(rows[:-1], todo)
    assert not ids_complete(rows[:-1] + [rows[0]], todo)  # a duplicate in place of a missing run
    assert ids_complete(rows + [{"part": "evo", "cell": 0, "arm": 0, "s": 0}], todo)  # other parts do not count


def test_tiny_pipeline_kill_rule(tmp_path):
    plan = replace(TINY, keep_callers=10_000.0)  # nothing can keep callers
    v = run_pipeline(plan, tmp_path / "data", 2)
    assert v == {**v, "part_b_run": False, "screen_passes": False}
    assert json.loads((tmp_path / "data" / "verdict_a.json").read_text())["kill"]
