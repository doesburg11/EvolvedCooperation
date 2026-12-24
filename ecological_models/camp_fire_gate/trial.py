"""The short evolving trial (PREREG.md). Two phases, then the go rule:

    python -m ecological_models.camp_fire_gate.trial run      (phase 1: gate, shuffled gate, no gate with and without crowding;
                                                               phase 2: random refusal at the gate arm's refusal rates)
    python -m ecological_models.camp_fire_gate.trial judge
"""

import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.camp_fire_gate.world import NONE, RAND, REAL, SHUF, simulate, summary
from ecological_models.camp_fire_screen.world import G0, PLACES

COSTS = (1.7, 2.3, 2.9, 3.5)            # k as a multiple of G0, as in the camp fire
JUDGED = (2.9, 3.5)                     # the go rule is read at these costs
STARTS = (0.0, 1.0)                     # fuel at the start; strictness starts at START_STRICT in every arm
START_STRICT = 0.5
SEEDS, STEPS, EVERY, HUNT, WORKERS = 3, 200_000, 5_000, 3, 24
ARMS = {"gate": (REAL, True), "shuffled gate": (SHUF, True), "random refusal": (RAND, True), "no gate": (NONE, True),
        "camp fire": (NONE, False)}
PHASE1 = ("gate", "shuffled gate", "no gate", "camp fire")
KEPT, STRICT_MIN, LOST, MAX_DEAD = 0.25, 0.3, 0.15, 1
DATA = Path(__file__).parent / "data"


def seed_of(ci, arm, start, s):
    return 300_000 + 1000 * ci + 100 * list(ARMS).index(arm) + 50 * int(start) + s


def one(job):
    ci, arm, start, s, p_join, p_expel = job
    gate, crowd = ARMS[arm]
    seed = seed_of(ci, arm, start, s)
    rows = simulate(seed, COSTS[ci] * G0, HUNT, PLACES, start, START_STRICT, gate, crowd, p_join, p_expel, STEPS, EVERY)
    late = summary(rows[len(rows) // 2:])
    return {"cost": COSTS[ci], "arm": arm, "start": start, "s": s, "seed": seed, "died out": bool(np.isnan(rows[-1, 0])),
            "fuel over time": np.round(rows[:, 1], 3).tolist(), "strict over time": np.round(rows[:, -7], 3).tolist(),
            **{k: float(v) for k, v in late.items()}}


def rates(phase1):
    """The gate arm's pooled refusal rates per cost: refusals over decisions, counted over the judged half of every gate run
    at that cost (both starts, all seeds); a run without recorded rows adds nothing."""
    out = {}
    for c in COSTS:
        g = [r for r in phase1 if r["arm"] == "gate" and r["cost"] == c]
        jt = sum(r["join_tries"] for r in g) or 1
        et = sum(r["expel_tries"] for r in g) or 1
        out[c] = (sum(r["join_refused"] for r in g) / jt, sum(r["expel_refused"] for r in g) / et)
    return out


def run():
    out = DATA / "trial.jsonl"
    assert not out.exists(), f"{out} exists: one run only"
    simulate(0, G0, HUNT, PLACES, 0.0, 0.5, REAL, True, 0.0, 0.0, 1000, 1000)
    jobs = [(ci, a, st, s, 0.0, 0.0) for ci in range(len(COSTS)) for a in PHASE1 for st in STARTS for s in range(SEEDS)]
    with Pool(WORKERS) as pool:
        phase1 = pool.map(one, jobs, chunksize=1)
    p = rates(phase1)
    jobs2 = [(ci, "random refusal", st, s, *p[COSTS[ci]]) for ci in range(len(COSTS)) for st in STARTS for s in range(SEEDS)]
    with Pool(WORKERS) as pool:
        phase2 = pool.map(one, jobs2, chunksize=1)
    DATA.mkdir(exist_ok=True)
    with out.open("w") as f:
        for r in phase1 + phase2:
            f.write(json.dumps(r) + "\n")
    (DATA / "rates.json").write_text(json.dumps({str(c): v for c, v in p.items()}, indent=1))


def cell(rows, arm, cost):
    rs = [r for r in rows if r["arm"] == arm and r["cost"] == cost]
    dead = sum(r["died out"] for r in rs)
    val = lambda k: float(np.mean([0.0 if r["died out"] else r[k] for r in rs]))     # a run that died out counts as 0
    keys = ("fuel", "strict", "move", "never", "predators", "outcasts", "at_fire_size", "join_refusal_rate", "expel_rate")
    return {"runs": len(rs), "died out": dead, **{k: val(k) for k in keys}}


def go_rule(table):
    """PREREG.md: at both judged costs, (i) gate fuel >= 0.25 and strictness >= 0.3; (ii) no gate (with crowding) fuel <= 0.15;
    (iii) shuffled gate and random refusal fuel <= 0.15; and at most MAX_DEAD died-out runs per arm and cost."""
    checks = {}
    for c in JUDGED:
        t = table[str(c)]
        checks[str(c)] = {
            "i gate kept": t["gate"]["fuel"] >= KEPT and t["gate"]["strict"] >= STRICT_MIN,
            "ii no gate lost": t["no gate"]["fuel"] <= LOST,
            "iii shuffled lost": t["shuffled gate"]["fuel"] <= LOST,
            "iii random refusal lost": t["random refusal"]["fuel"] <= LOST,
            "valid": all(t[a]["died out"] <= MAX_DEAD for a in ARMS),
        }
    return checks, all(all(v.values()) for v in checks.values())


def judge():
    rows = [json.loads(x) for x in (DATA / "trial.jsonl").open()]
    assert len(rows) == len(COSTS) * len(ARMS) * len(STARTS) * SEEDS
    table = {str(c): {a: cell(rows, a, c) for a in ARMS} for c in COSTS}
    checks, go = go_rule(table)
    verdict = {"GO": go, "checks": checks, "table": table}
    (DATA / "verdict.json").write_text(json.dumps(verdict, indent=1))
    print("GO" if go else "STOP")
    for c in COSTS:
        print(c, {a: (round(table[str(c)][a]["fuel"], 3), round(table[str(c)][a]["strict"], 3), table[str(c)][a]["died out"]) for a in ARMS})
    print(json.dumps(checks, indent=1))


if __name__ == "__main__":
    {"run": run, "judge": judge}[sys.argv[1]]()
