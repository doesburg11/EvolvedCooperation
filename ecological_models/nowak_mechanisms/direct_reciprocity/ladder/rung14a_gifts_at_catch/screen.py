#!/usr/bin/env python3
"""Rung 14a pilot screen: gifts only at a catch, on rung 13d's model (stated in SCREEN_RUNG14A.md before the run;
unregistered).

A donor turn takes place only if the donor caught a prey in the latest food phase (the previous step's). A closed
gate means no act: no decision, no draw, no record, no payoff. A give costs SCALE * c and is worth SCALE * b
(b / c = 3 as in every met rung; the decision rules do not depend on the scale). Built on the gate loop of
`rung9b_conserved_transfer/pilot_rung13d.py` (`GateMixin`: the bookkeeping of who caught a prey and the late
counters), with its own copy of the loop.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung14a_gifts_at_catch.screen
(`check` as the only argument runs the equivalence check alone).
"""

from __future__ import annotations

import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung9b_conserved_transfer.pilot_rung13d import GateMixin
from ..rung13d_prey_grass import run as r13d

SEEDS = (16990, 16991, 16992)
STEPS = 50_000
SCALES = (1, 2, 4)
ARMS = r13d.ARMS
HERE = Path(__file__).resolve().parent
OUT = HERE / "screen_output.jsonl"
TXT = HERE / "screen_output.txt"


class CatchGateMixin(GateMixin):
    gate_on = True

    def __init__(self, cfg):
        scale = float(cfg.pop("gift_scale"))
        cfg["gift_rule"] = "catch"
        cfg["gift_size"] = 0.0  # replaced below, once the model knows its cost and benefit
        super().__init__(cfg)
        self.gift = scale * self.cost
        self.recipient_gain = scale * self.benefit
        self.late_catcher_pair_turns = 0

    def _play_pair_games(self):
        # The prefixes of rungs 10, 9a and 7b (as in the rung 9b pilot's loop), then rung 3's loop with the gate.
        self.step_acts = 0
        self.step_gives = 0
        self.gave_this_step[:] = False
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        n = self.n_sites
        caught = np.fromiter((int(u) in self.caught_uids for u in self.uid), dtype=bool, count=n)
        late = self.step_index >= self.late_start
        if late:
            self.late_individual_steps += n
        payoff = np.zeros(n, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        first_member_first = self._draw_first_donor(len(pairs))
        for turn in range(self.turns_per_step):
            self._before_turn()
            acts = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                if self.gate_on and not caught[donor]:
                    continue
                act = self._choose_action(donor, recipient, self.last_action, self.last_payoff)
                acts.append((donor, recipient, act))
            for donor, recipient, act in acts:
                self.last_action[donor, recipient] = act
                if act == COOPERATE:
                    payoff[donor] -= self.gift
                    payoff[recipient] += self.recipient_gain
                    gives += 1
                donor_acts += 1
            self._after_turn(acts)
        if late:
            self.late_turns += donor_acts
        return payoff, gives / max(1, donor_acts)


CLASSES = {arm: type(f"CatchGate{r13d.ARM_CLASS[arm].__name__}", (CatchGateMixin, r13d.ARM_CLASS[arm]), {})
           for arm in ARMS}


def build(arm, seed, steps, scale):
    cfg = r13d.model_config(arm, seed, steps)
    cfg["gift_scale"] = scale
    return CLASSES[arm](cfg)


def check() -> None:
    """With the gate off and scale 1 the loop is rung 13d's registered model."""
    for arm in ARMS:
        ref = r13d.ARM_CLASS[arm](r13d.model_config(arm, 16999, 300))
        pilot = build(arm, 16999, 300, 1)
        pilot.gate_on = False
        for _ in range(300):
            ref.step()
            pilot.step()
        same = (np.array_equal(ref.strategy, pilot.strategy) and np.array_equal(ref.store, pilot.store)
                and np.array_equal(ref.uid, pilot.uid) and np.array_equal(ref.prey_cell, pilot.prey_cell)
                and np.array_equal(ref.prey_store, pilot.prey_store) and np.array_equal(ref.grass, pilot.grass)
                and ref.history == pilot.history
                and ref.rng.random() == pilot.rng.random() and ref.food_rng.random() == pilot.food_rng.random())
        if not same:
            raise RuntimeError(f"the pilot's loop does not reproduce rung 13d in arm {arm}")
    print("check: with the gate off the pilot's loop reproduces rung 13d over 300 steps in all four arms", flush=True)


def run(task):
    scale, arm, seed = task
    t0 = time.time()
    model = build(arm, seed, STEPS, scale)
    for _ in range(STEPS):
        model.step()
        if model.extinct_step is not None:
            break
    out = {"scale": scale, "arm": arm, "seed": seed, "extinct_step": model.extinct_step,
           "seconds": round(time.time() - t0, 1)}
    if model.extinct_step is not None:
        out.update(e1=0, e2=0)
        return out
    final = model.history[-1]
    shares = {name: float(final[f"{name}_frequency"]) for name in STRATEGY_NAMES}
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    late = max(1, model.late_individual_steps)
    c = model.count_late
    steps_late = max(1, c["steps"])
    out.update(
        e1=int(coop >= 0.60 and recip >= 0.50 and shares["ALLD"] <= 0.25), e2=int(coop >= 0.60),
        final_cooperation=coop, reciprocal=recip, **shares,
        pooled_cooperation_last_1000=model.pooled_gives / max(1, model.pooled_acts),
        turns_per_individual_step_late=model.late_turns / late,
        n_late=late / steps_late, fed_share_late=model.late_fed / late,
        prey_standing_late=c["standing"] / steps_late, prey_caught_late=c["caught"] / steps_late,
        prey_starved_late=c["starved"] / steps_late,
        fam_r_late=(model.fam_same_pair_steps_late / max(1, model.fam_pair_steps_late)
                    - model.fam_q_sum_pair_steps_late / max(1, model.fam_pair_steps_late))
        if hasattr(model, "fam_same_pair_steps_late") else None)
    return out


def summary(rows) -> str:
    L = [f"Rung 14a pilot screen: gifts only at a catch; {STEPS:,} steps; seeds {SEEDS}; sizes x{SCALES}", ""]
    for r in sorted(rows, key=lambda r: (r["scale"], ARMS.index(r["arm"]), r["seed"])):
        if r["extinct_step"] is not None:
            L.append(f"x{r['scale']} {r['arm']:14s} {r['seed']} predators died out at step {r['extinct_step']}")
            continue
        L.append(f"x{r['scale']} {r['arm']:14s} {r['seed']} E1 {r['e1']} E2 {r['e2']} coop {r['final_cooperation']:.3f} "
                 f"ALLD {r['ALLD']:.3f} recip {r['reciprocal']:.3f} ALLC {r['ALLC']:.3f} coop last 1,000 "
                 f"{r['pooled_cooperation_last_1000']:.3f} N {r['n_late']:.0f} prey {r['prey_standing_late']:.0f} "
                 f"caught {r['prey_caught_late']:.1f} donor turns per individual-step "
                 f"{r['turns_per_individual_step_late']:.3f}"
                 + (f" fam r {r['fam_r_late']:.3f}" if r.get("fam_r_late") is not None else ""))
    L.append("")
    held = []
    for scale in SCALES:
        ok = True
        for arm in ARMS:
            rs = [r for r in rows if r["scale"] == scale and r["arm"] == arm]
            e1, e2 = sum(r["e1"] for r in rs), sum(r["e2"] for r in rs)
            ok = ok and len(rs) == len(SEEDS) and (e1 == len(SEEDS) if arm.endswith("test") else e1 == 0 and e2 == 0)
            L.append(f"x{scale} {arm:14s}: E1 {e1}/{len(rs)} E2 {e2}/{len(rs)}")
        L.append(f"  -> x{scale}: {'pattern held in 3/3 of every arm' if ok else 'pattern not held'}")
        if ok:
            held.append(scale)
    complete = sorted((r["scale"], r["arm"], r["seed"]) for r in rows) == sorted(
        (s, a, x) for s in SCALES for a in ARMS for x in SEEDS)
    L += ["", ("Incomplete set of runs: no verdict" if not complete else
               f"Rule: GO, register size x{min(held)}" if held else "Rule: STOP, no size held the pattern")]
    return "\n".join(L) + "\n"


def main() -> None:
    check()
    tasks = [(scale, arm, seed) for scale in SCALES for arm in ARMS for seed in SEEDS]
    OUT.write_text("")
    with Pool(16) as pool:
        for row in pool.imap_unordered(run, tasks):
            with OUT.open("a") as f:
                f.write(json.dumps(row) + "\n")
    rows = [json.loads(line) for line in OUT.read_text().splitlines()]
    txt = summary(rows)
    TXT.write_text(txt)
    print(txt)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check()
    elif len(sys.argv) > 1 and sys.argv[1] == "report":
        print(summary([json.loads(line) for line in OUT.read_text().splitlines()]))
    else:
        main()
