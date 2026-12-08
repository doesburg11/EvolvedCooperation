#!/usr/bin/env python3
"""Rung 9b pilot on rung 13d's model: conserved transfer with three gift rules (2026-12-08; a pilot screen, not a
registered run).

Rung 13d's model (grid, predators that catch prey worth 20 units, prey that breed, move, eat grass and starve;
births at S >= 125, upkeep 3, starvation below 25) with conserved gifts: a give takes G from the donor and adds G
to the recipient (b = c in energy). The strategies' decision rules are unchanged (see `pilot_rung10.py`: WSLS still
scores acts with b = 1.5 and c = 0.5). Only the energy moved by a give and the gate on a donor turn change.

Earlier pilots (`THEORY_SCREEN_RUNG9B.md`): on rung 9a's and on rung 10's well-mixed models, gifts whatever the
stores, gifts on need (recipient below 50) and gifts after the donor's own catch all failed (G = 0.5). This pilot
repeats the plain rule on the spatial predator-prey base and adds two rules that were not piloted.

Gift rules (a gate on each donor turn; when the gate is closed the turn has no act: no decision, no random draw, no
action record written, no payoff, as in the earlier pilots; pairs are formed as before):
- "any", G = 0.5: no gate (rung 9b as planned);
- "share", G = 3.0: the donor caught a prey in the previous step and the recipient's start-of-step store is below
  NEED_LINE = 50 (sharing a catch with a hungry partner; at most 3 donor turns per step, so up to 9 of the 20
  units);
- "richer", G = 0.5: the donor's start-of-step store is above the recipient's (frequent acts, from the fuller to
  the emptier store).

Cells: the three rules; rung 13d's four arms; seeds 15990-15992 (outside every registered range); 50,000 steps.

Kill rule (written before the run): the pilot points to a rung only if, in at least one cell, both test arms meet
E1 (cooperation >= 0.60, reciprocal >= 0.50, ALLD <= 0.25 at history entry 50,000) in 3/3 runs and both shuffled
arms fail E1 and E2 in 3/3 runs. Otherwise rung 9b is recorded as not viable on this base with these rules, no
further gift rule is tried, and the next step needs the user.

Check before the run (`check`): with G = c, the recipient getting b and no gate, the pilot's loop reproduces rung
13d's registered model exactly over 300 steps in all four arms.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.pilot_rung13d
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
from ..rung13d_prey_grass import run as r13d

SEEDS = (15990, 15991, 15992)
STEPS = 50_000
NEED_LINE = 50.0
CELLS = (("any", 0.5), ("share", 3.0), ("richer", 0.5))
ARMS = r13d.ARMS
OUT = Path(__file__).resolve().parent / "pilot_rung13d_output.jsonl"


class GateMixin:
    def __init__(self, cfg):
        self.rule = cfg.pop("gift_rule")
        self.gift = float(cfg.pop("gift_size"))
        super().__init__(cfg)
        self.caught_uids: set[int] = set()
        self.recipient_gain = self.gift  # conserved transfer; the equivalence check sets it to b
        self.late_turns = 0
        self.late_individual_steps = 0
        self.late_below_line = 0
        self.late_fed = 0

    def _draw_food(self):
        food = super()._draw_food()
        got = np.broadcast_to(food, (self.n_sites,)) > 0
        self.caught_uids = set(self.uid[got].tolist())
        if self.step_index >= self.late_start:
            self.late_fed += int(got.sum())
        return food

    def _play_pair_games(self):
        # The prefixes of rungs 10, 9a and 7b (in that MRO order), then rung 3's loop with the gate and conserved
        # energy (the donor pays G, the recipient gets G). The grid rungs add no prefix of their own.
        self.step_acts = 0
        self.step_gives = 0
        self.gave_this_step[:] = False
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        n = self.n_sites
        store = self.store.copy()
        needy = store < NEED_LINE
        caught = np.fromiter((int(u) in self.caught_uids for u in self.uid), dtype=bool, count=n)
        late = self.step_index >= self.late_start
        if late:
            self.late_individual_steps += n
            self.late_below_line += int(needy.sum())
        payoff = np.zeros(n, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        first_member_first = self._draw_first_donor(len(pairs))
        rule = self.rule
        for turn in range(self.turns_per_step):
            self._before_turn()
            acts = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                if rule == "share":
                    if not (caught[donor] and needy[recipient]):
                        continue
                elif rule == "richer":
                    if not store[donor] > store[recipient]:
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


CLASSES = {arm: type(f"Gate{r13d.ARM_CLASS[arm].__name__}", (GateMixin, r13d.ARM_CLASS[arm]), {}) for arm in ARMS}


def build(arm, seed, steps, rule, gift):
    cfg = r13d.model_config(arm, seed, steps)
    cfg["gift_rule"] = rule
    cfg["gift_size"] = gift
    return CLASSES[arm](cfg)


def check() -> None:
    """With G = c, the recipient getting b and no gate, the loop is rung 13d's registered model."""
    for arm in ARMS:
        ref = r13d.ARM_CLASS[arm](r13d.model_config(arm, 15999, 300))
        pilot = build(arm, 15999, 300, "any", 0.5)
        pilot.gift = pilot.cost
        pilot.recipient_gain = pilot.benefit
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
    print("check: the pilot's loop reproduces rung 13d over 300 steps in all four arms", flush=True)


def run(task):
    rule, gift, arm, seed = task
    t0 = time.time()
    model = build(arm, seed, STEPS, rule, gift)
    for _ in range(STEPS):
        model.step()
        if model.extinct_step is not None:
            break
    out = {"rule": rule, "gift": gift, "arm": arm, "seed": seed, "extinct_step": model.extinct_step,
           "energy_residual_max": float(model.energy_residual_max), "seconds": round(time.time() - t0, 1)}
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
        gives_per_individual_step_last_1000=model.pooled_gives / max(1.0, sum(
            h["n_before"] for h in model.history[-model.pooled_steps:])),
        n_late=late / steps_late, below_line_late=model.late_below_line / late, fed_share_late=model.late_fed / late,
        prey_standing_late=c["standing"] / steps_late, prey_caught_late=c["caught"] / steps_late,
        prey_starved_late=c["starved"] / steps_late,
        fam_r_late=(model.fam_same_pair_steps_late / max(1, model.fam_pair_steps_late)
                    - model.fam_q_sum_pair_steps_late / max(1, model.fam_pair_steps_late))
        if hasattr(model, "fam_same_pair_steps_late") else None)
    return out


def main() -> None:
    check()
    tasks = [(rule, gift, arm, seed) for rule, gift in CELLS for arm in ARMS for seed in SEEDS]
    OUT.write_text("")
    with Pool(16) as pool:
        for row in pool.imap_unordered(run, tasks):
            with OUT.open("a") as f:
                f.write(json.dumps(row) + "\n")
            if row["extinct_step"] is not None:
                print(f"{row['rule']:6s} {row['arm']:14s} {row['seed']} predators died out at step "
                      f"{row['extinct_step']} ({row['seconds']} s)", flush=True)
                continue
            print(f"{row['rule']:6s} {row['arm']:14s} {row['seed']} E1 {row['e1']} E2 {row['e2']} coop "
                  f"{row['final_cooperation']:.3f} ALLD {row['ALLD']:.3f} recip {row['reciprocal']:.3f} ALLC "
                  f"{row['ALLC']:.3f} N {row['n_late']:.0f} prey {row['prey_standing_late']:.0f} turns "
                  f"{row['turns_per_individual_step_late']:.3f} ({row['seconds']} s)", flush=True)
    rows = [json.loads(line) for line in OUT.read_text().splitlines()]
    print(f"\nSummary (ranges over {len(SEEDS)} seeds)")
    go = False
    for rule, gift in CELLS:
        ok = True
        for arm in ARMS:
            rs = [r for r in rows if r["rule"] == rule and r["arm"] == arm]
            alive = [r for r in rs if r["extinct_step"] is None]
            e1, e2 = sum(r["e1"] for r in rs), sum(r["e2"] for r in rs)
            ok = ok and (e1 == len(SEEDS) if arm.endswith("test") else e1 == 0 and e2 == 0)

            def rng(key, fmt="{:.2f}"):
                vals = [r[key] for r in alive]
                return f"{fmt.format(min(vals))}-{fmt.format(max(vals))}" if vals else "-"
            print(f"  {rule:6s} G={gift} {arm:14s}: E1 {e1}/{len(rs)} E2 {e2}/{len(rs)}; died out "
                  f"{len(rs) - len(alive)}; coop {rng('final_cooperation')}; ALLD {rng('ALLD')}; recip "
                  f"{rng('reciprocal')}; ALLC {rng('ALLC')}; coop last 1,000 {rng('pooled_cooperation_last_1000')}; "
                  f"donor turns per individual-step {rng('turns_per_individual_step_late', '{:.3f}')}; gives per "
                  f"individual-step {rng('gives_per_individual_step_last_1000', '{:.3f}')}; N "
                  f"{rng('n_late', '{:.0f}')}; below 50 {rng('below_line_late')}; fed {rng('fed_share_late', '{:.3f}')}; "
                  f"prey {rng('prey_standing_late', '{:.0f}')}; caught {rng('prey_caught_late', '{:.1f}')}; starved "
                  f"{rng('prey_starved_late', '{:.1f}')}")
        print(f"  -> {rule}: {'pattern held in 3/3 of every arm' if ok else 'pattern not held'}")
        go = go or ok
    print(f"\nKill rule: {'GO: at least one cell held the pattern' if go else 'KILL: no cell held the pattern'}")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check()
    else:
        main()
