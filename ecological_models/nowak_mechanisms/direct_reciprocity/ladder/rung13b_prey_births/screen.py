#!/usr/bin/env python3
"""Rung 13b pilot screen: prey that breed, on rung 13a's model (drafted 2026-12-07; unregistered).

Rung 13a lets 100 prey appear per step on uniformly random cells, whatever the predators do. This pilot replaces
only the number that appears: prey now come from prey. Everything else (rung 11b's classes and configuration,
movement 0.2, capture by a predator on the same cell, 20 units per prey) is as in rung 13a.

Rule of a step's food phase:
1. births: B ~ Binomial(prey standing, RHO) offspring (one food-stream call), plus M immigrants, each on a
   uniformly random cell (one food-stream call over the 900 cells);
2. capture: as rung 13a (every prey on a cell with a predator is caught by a random predator on that cell);
3. crowding: a cell without a predator keeps at most one prey; the excess is lost.
Start: P0 prey on distinct random cells (food stream). Prey do not move, eat or starve.

Variants: RHO x M (see VARIANTS). Four arms per variant (rung 11b's). Unregistered seeds.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13b_prey_births.screen full
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np

from ..rung11b_local_births import run as r11b
from ..rung10_population import model as m10

PREY_VALUE = 20.0
P0 = 100
N_STRATEGIES = 5
MODES = {"smoke": (3_000, (14970,)), "full": (50_000, (14970, 14971, 14972))}
ARMS = ("grid_test", "grid_shuffled", "local_test", "local_shuffled")
VARIANTS = tuple((rho, m) for rho in (0.1, 0.3, 1.0) for m in (0, 5))
FULL_VARIANTS = tuple(v for v in VARIANTS if v[1] > 0)  # m = 0: prey and predators extinct within about 100 steps (smoke)


class BreedingPreyMixin:
    rho = 0.3
    immigrants = 0

    def __init__(self, cfg):
        super().__init__(cfg)
        self.cells = self.side * self.side
        self.prey = np.zeros(self.cells, dtype=np.int64)
        self.prey[self.food_rng.choice(self.cells, size=P0, replace=False)] = 1
        self.appeared = P0
        self.caught = 0
        self.lost = 0
        self.born = 0
        self.prey_extinct_step = None
        self.prey_min = P0
        self.late = dict(steps=0, caught=0, standing=0, born=0, lost=0, fed=0, ind=0)
        self.standing_trace = []

    def _draw_food(self):
        n = self.n_sites
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        standing = int(self.prey.sum())
        born = int(self.food_rng.binomial(standing, self.rho)) if standing else 0
        arrivals = born + self.immigrants
        if arrivals:
            self.prey += np.bincount(self.food_rng.integers(0, self.cells, size=arrivals), minlength=self.cells)
        self.appeared += arrivals
        self.born += born
        order = np.argsort(cell, kind="stable")
        starts = np.concatenate([[0], np.cumsum(occupants)])
        food = np.zeros(n)
        caught = 0
        for c in np.flatnonzero((self.prey > 0) & (occupants > 0)):
            members = order[starts[c]:starts[c + 1]]
            k = int(self.prey[c])
            winners = members[self.food_rng.integers(0, len(members), size=k)]
            np.add.at(food, winners, PREY_VALUE)
            caught += k
            self.prey[c] = 0
        lost = int(np.sum(np.maximum(self.prey - 1, 0)))
        np.minimum(self.prey, 1, out=self.prey)
        self.caught += caught
        self.lost += lost
        standing = int(self.prey.sum())
        if self.appeared != self.caught + self.lost + standing:
            raise RuntimeError("prey balance violated")
        self.prey_min = min(self.prey_min, standing)
        if standing == 0 and self.prey_extinct_step is None:
            self.prey_extinct_step = self.step_index
        if self.step_index % 1000 == 0:
            self.standing_trace.append((self.step_index, standing, n))
        if self.step_index >= self.late_start:
            d = self.late
            d["steps"] += 1; d["caught"] += caught; d["standing"] += standing; d["born"] += born  # noqa: E702
            d["lost"] += lost; d["fed"] += int(np.count_nonzero(food)); d["ind"] += n  # noqa: E702
        self.food_per_step = float(food.sum())  # bypasses rung 10's fixed-inflow check (pilot only)
        return food


CLASSES = {}
for _arm in ARMS:
    for _rho, _m in VARIANTS:
        CLASSES[_arm, _rho, _m] = type(f"Breeding{r11b.ARM_CLASS[_arm].__name__}",
                                       (BreedingPreyMixin, r11b.ARM_CLASS[_arm]), {"rho": _rho, "immigrants": _m})


def job(task):
    arm, rho, m, seed, steps = task
    # Pilot only: rung 10's bounds assume a fixed inflow of 2,000 units per step. Lifted here, in the worker
    # process (moved from import time after the pilot was run, so that importing this module changes nothing).
    m10.ENERGY_MAX, m10.N_MAX = 1e9, 10**7
    cfg = r11b.model_config(arm, seed, steps)
    model = CLASSES[arm, rho, m](cfg)
    for _ in range(steps):
        model.step()
        if model.extinct_step is not None:
            break
    out = dict(arm=arm, rho=rho, m=m, seed=seed, extinct=model.extinct_step, prey_extinct=model.prey_extinct_step,
               prey_min=model.prey_min, trace=model.standing_trace, late=model.late, n_end=model.n_sites)
    if model.extinct_step is None:
        model.food_per_step = 2000
        row = r11b.rung11a.build_row(model, r11b.RUNG11A_ARM[arm], seed, cfg)
        row.update(r11b.family_diagnostics(model))
        out.update({k: row[k] for k in (
            "final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency",
            "final_ALLC_frequency", "n_before_mean_late", "n_before_min", "n_before_max", "fam_r_pair_steps",
            "retention", "unpaired_share", "turnovers", "share_history", "pooled_cooperation_last_1000")})
    return out


def line(o) -> str:
    head = f"rho {o['rho']:<4} m {o['m']}  {o['arm']:14s} seed {o['seed']}"
    tr = " ".join(f"{p}/{n}" for _, p, n in o["trace"][:: max(1, len(o["trace"]) // 10)])
    if o["extinct"] is not None:
        return f"{head}  PREDATORS EXTINCT at {o['extinct']}  prey extinct {o['prey_extinct']}  prey/N: {tr}"
    e1 = int(r11b.meets_endpoints(o["final_mean_cooperation_rate"], o["final_reciprocal_strategy_frequency"],
                                  o["final_ALLD_frequency"]))
    e2 = int(r11b.meets_e2(o["final_mean_cooperation_rate"]))
    ent = [e for e in o["share_history"] if e[0] >= 10_000]
    ok = sum(1 for e in ent if sum(e[1][2:]) >= 0.50 and e[1][1] <= 0.25)
    d = o["late"]
    s = max(d["steps"], 1)
    return (f"{head}  E1 {e1} E2 {e2}  coop {o['final_mean_cooperation_rate']:.3f} recip "
            f"{o['final_reciprocal_strategy_frequency']:.3f} ALLD {o['final_ALLD_frequency']:.3f}  N late "
            f"{o['n_before_mean_late']:.0f} (min {o['n_before_min']:.0f})  prey late {d['standing'] / s:.0f} "
            f"(min {o['prey_min']}, extinct {o['prey_extinct']})  caught/step {d['caught'] / s:.1f} born/step "
            f"{d['born'] / s:.1f} lost/step {d['lost'] / s:.1f} fed {d['fed'] / max(d['ind'], 1):.3f}  r "
            f"{o['fam_r_pair_steps']:.3f} ret {o['retention']:.3f} unpaired {o['unpaired_share']:.3f} turnovers "
            f"{o['turnovers']:.0f}  ok {ok}/{len(ent)}  prey/N: {tr}")


def main() -> None:
    mode = sys.argv[1]
    steps, seeds = MODES[mode]
    variants = FULL_VARIANTS if mode == "full" else VARIANTS
    tasks = [(a, rho, m, s, steps) for rho, m in variants for a in ARMS for s in seeds]
    with Pool(min(len(tasks), 24)) as pool:
        rows = pool.map(job, tasks, chunksize=1)
    print(f"Rung 13b pilot screen ({mode}): breeding prey on rung 13a's rule; {steps:,} steps; seeds {seeds}; "
          f"start {P0} prey")
    for o in rows:
        print(line(o))


if __name__ == "__main__":
    main()
