#!/usr/bin/env python3
"""Rung 9b pilot on rung 10's model: conserved transfer with three gift rules (2026-12-05; part of the screen, not
a registered run).

Rung 10's model (variable N, births at S >= 125, starvation below 25 not refilled, fixed food 2,000 per step in
catches of 20) with conserved gifts: a give takes c = 0.5 from the donor and adds c = 0.5 to the recipient (b = c
in energy). The strategies' decision rules are unchanged from rungs 3-10 (TFT and GTFT read the partner's last act
toward me; WSLS still judges b * [partner's act] - c * [my act] with b = 1.5, c = 0.5 against the aspiration 1.0,
i.e. it scores acts as before; with b = c in energy, R = P and WSLS's energy payoffs could not tell mutual giving
from mutual refusal). Only the energy moved by a give changes.

Gift rules (a gate on each donor turn; when the gate is closed the turn has no act: no decision, no random draw, no
record written, no payoff, as in the first 9b pilot):
- "any": no gate (rung 9b as planned; the screen's case a, effective b / c 1 in the baseline);
- "need": the recipient's start-of-step store is below NEED_LINE = 50 (case c);
- "catch": the donor got a catch in the previous step's food (case b2: the donor sees only its own catch).

Cells: rules any, need and catch at upkeep 3 (rung 10 as registered), and catch at upkeep 0; arms test and
shuffled; seeds 90101-90104 (outside every registered range); 50,000 steps.

Reported per run: final shares (history entry 50,000) and whether the registered endpoints are met; cooperation
pooled over the last 1,000 steps (gives / donor acts); donor acts per individual-step over the last 10,000 steps;
mean N over the last 10,000 steps; share of start-of-step stores below 50 (last 10,000 steps); pairs: of the pairs
that ended with at least one gift, the share with gifts in both directions, and the mean number of gifts per such
pair (known defect, found in the Codex review: a pair that splits and immediately re-pairs is merged into one
partnership, so these two counts are not reported); pairs broken by a death against pairs formed.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung9b_conserved_transfer.pilot_rung10
"""

from __future__ import annotations

import json
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung10_population import run as rung10
from ..rung10_population.model import PopulationShuffled, PopulationTest

SEEDS = (90101, 90102, 90103, 90104)
STEPS = 50_000
LATE = 10_000
NEED_LINE = 50.0
CELLS = (("any", 3.0), ("need", 3.0), ("catch", 3.0), ("catch", 0.0))
ARMS = ("test", "shuffled")
OUT = Path(__file__).resolve().parent / "pilot_rung10_output.jsonl"


class GateMixin:
    def __init__(self, cfg):
        self.rule = cfg.pop("gift_rule")
        super().__init__(cfg)
        self.caught_uids: set[int] = set()
        self.recipient_gain = self.cost  # conserved transfer; the equivalence check sets it to b
        self.late_acts = 0
        self.late_individual_steps = 0
        self.late_below_50 = 0
        self.pair_gifts: dict[tuple[int, int], list[int]] = {}  # (uid a, uid b), a < b: [gifts a->b, gifts b->a]
        self.pairs_ended_with_gift = 0
        self.pairs_ended_both_ways = 0
        self.gifts_in_ended_pairs = 0

    def _draw_food(self):
        food = super()._draw_food()
        got = np.broadcast_to(food, (self.n_sites,)) > 0
        self.caught_uids = set(self.uid[got].tolist())
        return food

    def _gate(self, donor: int, recipient: int, needy: np.ndarray, caught: np.ndarray) -> bool:
        if self.rule == "any":
            return True
        if self.rule == "need":
            return bool(needy[recipient])
        return bool(caught[donor])

    def _close_pairs(self, live: set[tuple[int, int]]) -> None:
        for key in [k for k in self.pair_gifts if k not in live]:
            ab, ba = self.pair_gifts.pop(key)
            if ab + ba:
                self.pairs_ended_with_gift += 1
                self.pairs_ended_both_ways += int(ab > 0 and ba > 0)
                self.gifts_in_ended_pairs += ab + ba

    def _play_pair_games(self):
        # The prefixes of rungs 10, 9a and 7b (in that MRO order), then rung 3's loop with the gate and conserved
        # energy (the donor pays c, the recipient gets c).
        self.step_acts = 0
        self.step_gives = 0
        self.gave_this_step[:] = False
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        n = self.n_sites
        needy = self.store < NEED_LINE
        caught = np.fromiter((int(u) in self.caught_uids for u in self.uid), dtype=bool, count=n)
        late = self.step_index >= STEPS - LATE
        if late:
            self.late_individual_steps += n
            self.late_below_50 += int(needy.sum())
        payoff = np.zeros(n, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        uid = self.uid
        live = set()
        for i, j in pairs:
            a, b = int(uid[i]), int(uid[j])
            live.add((a, b) if a < b else (b, a))
        self._close_pairs(live)
        for key in live:
            self.pair_gifts.setdefault(key, [0, 0])
        first_member_first = self._draw_first_donor(len(pairs))
        for turn in range(self.turns_per_step):
            self._before_turn()
            acts = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                if not self._gate(donor, recipient, needy, caught):
                    continue
                act = self._choose_action(donor, recipient, self.last_action, self.last_payoff)
                acts.append((donor, recipient, act))
            for donor, recipient, act in acts:
                self.last_action[donor, recipient] = act
                if act == COOPERATE:
                    payoff[donor] -= self.cost
                    payoff[recipient] += self.recipient_gain
                    gives += 1
                    a, b = int(uid[donor]), int(uid[recipient])
                    if a < b:
                        self.pair_gifts[(a, b)][0] += 1
                    else:
                        self.pair_gifts[(b, a)][1] += 1
                donor_acts += 1
            self._after_turn(acts)
        if late:
            self.late_acts += donor_acts
        return payoff, gives / max(1, donor_acts)


class GateTest(GateMixin, PopulationTest):
    pass


class GateShuffled(GateMixin, PopulationShuffled):
    pass


def run(task):
    rule, upkeep, arm, seed = task
    t0 = time.time()
    cfg = rung10.model_config(arm, seed, STEPS)
    cfg["upkeep"] = upkeep
    cfg["gift_rule"] = rule
    model = (GateShuffled if arm == "shuffled" else GateTest)(cfg)
    for _ in range(STEPS):
        model.step()
    final = model.history[-1]
    n_late = [h["n_before"] for h in model.history[-LATE:]]
    shares = {name: float(final[f"{name}_frequency"]) for name in STRATEGY_NAMES}
    coop = float(final["mean_cooperation_rate"])
    recip = float(final["reciprocal_strategy_frequency"])
    ended_total = model.new_pairs  # every pair formed has ended or is still live; approximate ends by formations
    return {
        "rule": rule, "upkeep": upkeep, "arm": arm, "seed": seed,
        "met": int(coop >= 0.60 and recip >= 0.50 and shares["ALLD"] <= 0.25),
        "final_cooperation": coop, "reciprocal": recip, **shares,
        "pooled_cooperation_last_1000": model.pooled_gives / max(1, model.pooled_acts),
        "acts_per_individual_step_late": model.late_acts / max(1, model.late_individual_steps),
        "n_late": float(np.mean(n_late)),
        "below_50_late": model.late_below_50 / max(1, model.late_individual_steps),
        "gifted_pairs_ended": model.pairs_ended_with_gift,
        "both_ways_share": model.pairs_ended_both_ways / max(1, model.pairs_ended_with_gift),
        "gifts_per_gifted_pair": model.gifts_in_ended_pairs / max(1, model.pairs_ended_with_gift),
        "pairs_formed": int(ended_total),
        "pairs_broken_by_death": int(model.pairs_broken_by_death),
        "energy_residual_max": float(model.energy_residual_max),
        "seconds": round(time.time() - t0, 1),
    }


def main() -> None:
    # Expensive cells first so that the pool stays busy.
    tasks = [(rule, u, arm, seed) for rule, u in sorted(CELLS, key=lambda c: c[1]) for arm in ARMS for seed in SEEDS]
    OUT.write_text("")
    with Pool(16) as pool:
        for row in pool.imap_unordered(run, tasks):
            with OUT.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print(f"{row['rule']:5s} u={row['upkeep']:.0f} {row['arm']:8s} {row['seed']} met {row['met']} coop "
                  f"{row['final_cooperation']:.3f} ALLD {row['ALLD']:.3f} recip {row['reciprocal']:.3f} N "
                  f"{row['n_late']:.0f} ({row['seconds']} s)", flush=True)
    rows = [json.loads(line) for line in OUT.read_text().splitlines()]
    print("\nSummary (ranges over 4 seeds)")
    for rule, u in CELLS:
        for arm in ARMS:
            rs = [r for r in rows if r["rule"] == rule and r["upkeep"] == u and r["arm"] == arm]

            def rng(key, fmt="{:.2f}"):
                vals = [r[key] for r in rs]
                return f"{fmt.format(min(vals))}-{fmt.format(max(vals))}"
            print(f"  {rule:5s} u={u:.0f} {arm:8s}: met {sum(r['met'] for r in rs)}/4; ALLD {rng('ALLD')}; recip "
                  f"{rng('reciprocal')}; ALLC {rng('ALLC')}; coop (last 1,000) {rng('pooled_cooperation_last_1000')};"
                  f" acts per individual-step {rng('acts_per_individual_step_late')}; N {rng('n_late', '{:.0f}')};"
                  f" below 50 {rng('below_50_late')}; gifted pairs both ways {rng('both_ways_share')}; gifts per"
                  f" gifted pair {rng('gifts_per_gifted_pair', '{:.1f}')}")


if __name__ == "__main__":
    main()
