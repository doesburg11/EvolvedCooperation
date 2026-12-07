#!/usr/bin/env python3
"""Rung 12 pilot screen: local food on rung 11b's model (drafted 2026-12-07, after rung 11c; unregistered).

Rung 11b deals 100 catches of 20 units per step to random living individuals, wherever they are. This pilot
replaces only that rule, in two candidate forms, and leaves everything else (classes, configuration, movement 0.2,
random streams other than the food stream's use) as in rung 11b:

- `grass`: every cell holds grass. Each step every cell first regrows RHO = 2000 / 900 units, up to CAP = 20; then
  the individuals on a cell eat all of its grass, split equally. All cells start empty. No random draws.
  At most 2,000 units per step are eaten in the long run (less when grass sits at the cap on empty cells).
- `packets`: each step 100 packets of 20 units land on uniformly random cells (the food stream's draw, over cells
  instead of individuals) and stay until eaten. Each packet on an occupied cell goes to a uniformly random
  occupant of that cell (food stream), so an individual can get more than one. Empty cells keep their packets.
  This keeps rung 8b's lumpy catches; it is close to rung 13a's "prey that appear at a fixed rate".

Four arms per rule (rung 11b's): test / shuffled x random / parent-cell births. Seeds 14980-14982 (unregistered).

It is a pilot of the real model, so it shows outcomes; nothing here is registered. The model's food check (exactly
2,000 units per step) is bypassed by setting `food_per_step` to the amount eaten each step.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung12_grass.screen full
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np

from ..rung11b_local_births import run as r11b

RHO = 2000.0 / 900.0
CAP = 20.0
PACKETS = 100
PACKET_SIZE = 20.0
N_STRATEGIES = 5
MODES = {"smoke": (2_000, (14980,)), "full": (50_000, (14980, 14981, 14982))}
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
RULES = ("grass", "packets")


class LocalFoodMixin:
    food_rule = "grass"

    def __init__(self, cfg):
        super().__init__(cfg)
        cells = self.side * self.side
        self.stock = np.zeros(cells)
        self.eaten_total = 0.0
        self.eaten_late = 0.0
        self.stock_sum_late = 0.0
        self.late_food_steps = 0
        self.eaten_by_strategy = np.zeros(N_STRATEGIES)
        self.eaters_late = 0  # individual-steps with food > 0, late
        self.individual_steps_late = 0

    def _draw_food(self):
        n = self.n_sites
        cells = self.side * self.side
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=cells)
        food = np.zeros(n)
        if self.food_rule == "grass":
            self.stock = np.minimum(self.stock + RHO, CAP)
            food = self.stock[cell] / occupants[cell]
            self.stock[occupants > 0] = 0.0
        else:
            draws = self.food_rng.integers(0, cells, size=PACKETS)
            self.stock += np.bincount(draws, minlength=cells)
            order = np.argsort(cell, kind="stable")
            starts = np.concatenate([[0], np.cumsum(occupants)])
            for c in np.flatnonzero((self.stock > 0) & (occupants > 0)):
                members = order[starts[c]:starts[c + 1]]
                k = int(self.stock[c])
                winners = members[self.food_rng.integers(0, len(members), size=k)]
                np.add.at(food, winners, PACKET_SIZE)
                self.stock[c] = 0.0
        total = float(np.sum(food))
        self.food_per_step = total  # bypasses rung 10's "exactly 2,000 units" check (pilot only)
        self.eaten_total += total
        self.eaten_by_strategy += np.bincount(self.strategy, weights=food, minlength=N_STRATEGIES)
        if self.step_index >= self.late_start:
            unit = 1.0 if self.food_rule == "grass" else PACKET_SIZE
            self.eaten_late += total
            self.stock_sum_late += float(self.stock.sum()) * unit
            self.late_food_steps += 1
            self.eaters_late += int(np.count_nonzero(food > 0))
            self.individual_steps_late += n
        return food


CLASSES = {}
for _arm in ARMS:
    for _rule in RULES:
        CLASSES[_arm, _rule] = type(f"{_rule.title()}{r11b.ARM_CLASS[_arm].__name__}",
                                    (LocalFoodMixin, r11b.ARM_CLASS[_arm]), {"food_rule": _rule})


def job(task):
    arm, rule, seed, steps = task
    cfg = r11b.model_config(arm, seed, steps)
    model = CLASSES[arm, rule](cfg)
    for _ in range(steps):
        model.step()
        if model.extinct_step is not None:
            break
    model.food_per_step = 2000
    row = r11b.rung11a.build_row(model, r11b.RUNG11A_ARM[arm], seed, cfg)
    row.update(r11b.family_diagnostics(model))
    if arm in r11b.SHUFFLED_ARMS:
        row.update(r11b.source_diagnostics(model))
    ls = max(model.late_food_steps, 1)
    row.update(arm=arm, rule=rule, seed=seed, eaten_per_step=model.eaten_total / max(model.step_index, 1),
               eaten_per_step_late=model.eaten_late / ls, stock_late=model.stock_sum_late / ls,
               eaters_late=model.eaters_late / max(model.individual_steps_late, 1))
    return row


def stable(row) -> tuple[int, int]:
    entries = [e for e in row["share_history"] if e[0] >= 10_000]
    return sum(1 for e in entries if sum(e[1][2:]) >= 0.50 and e[1][1] <= 0.25), len(entries)


def line(row) -> str:
    f = lambda k: "   n/a" if row[k] == "" else f"{row[k]:6.3f}"  # noqa: E731
    alive = row["extinct_step"] == ""
    e1 = int(alive and r11b.meets_endpoints(row["final_mean_cooperation_rate"],
                                            row["final_reciprocal_strategy_frequency"], row["final_ALLD_frequency"]))
    e2 = int(alive and r11b.meets_e2(row["final_mean_cooperation_rate"]))
    ok, n = stable(row)
    return (f"{row['rule']:7s} {row['arm']:14s} seed {row['seed']}  E1 {e1} E2 {e2} extinct {row['extinct_step'] or '-'}"
            f"  coop {f('final_mean_cooperation_rate')} last-1000 {f('pooled_cooperation_last_1000')}"
            f"  recip {f('final_reciprocal_strategy_frequency')} ALLD {f('final_ALLD_frequency')}"
            f" ALLC {f('final_ALLC_frequency')}  N late {row['n_before_mean_late']:6.0f}"
            f"  eaten/step late {row['eaten_per_step_late']:7.1f} stock late {row['stock_late']:8.1f}"
            f" fed share {row['eaters_late']:.3f}"
            f"  r {f('fam_r_pair_steps')} r late {f('fam_r_pair_steps_late')} po {f('fam_po_share')}"
            f"  retention {f('retention')} unpaired {f('unpaired_share')}  entries ok {ok}/{n}")


def main() -> None:
    mode = sys.argv[1]
    steps, seeds = MODES[mode]
    tasks = [(a, rule, s, steps) for rule in RULES for a in ARMS for s in seeds]
    with Pool(min(len(tasks), 24)) as pool:
        rows = pool.map(job, tasks, chunksize=1)
    print(f"Rung 12 pilot screen ({mode}): rung 11b's model with a local food rule; {steps:,} steps; seeds {seeds}")
    print("E1/E2 from the last history entry; eaten/step and stock: means over the last 10,000 steps (food units); "
          "fed share: individual-steps with any food; r = family-identity assortment among partners; entries ok = "
          "share-history entries from step 10,000 with reciprocal >= 0.50 and ALLD <= 0.25")
    for row in rows:
        print(line(row))


if __name__ == "__main__":
    main()
