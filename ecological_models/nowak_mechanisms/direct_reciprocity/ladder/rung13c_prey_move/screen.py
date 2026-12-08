#!/usr/bin/env python3
"""Rung 13c pilot screen: prey that move, on rung 13b's rule (drafted 2026-12-08; unregistered).

Rung 13b's prey breed (rate 0.3 per step, 5 immigrants per step, at most one prey on a predator-free cell) but
stay on their cell until caught. This pilot adds one thing: prey move at random. Everything else (rung 11b's
classes and configuration, predator movement 0.2, capture by a predator on the same cell, 20 units per prey,
rung 13b's births, immigrants and crowding limit) is as in rung 13b.

Rule of a step's food phase:
0. movement (new): the cells that hold a prey are taken in increasing cell index (at most one prey per cell
   stands before the food phase); one food-stream call draws a uniform per prey; a prey with uniform < MU moves
   one cell in one of the four directions (one food-stream call over the movers, rung 11a's DIRECTIONS, torus);
1. births, 2. capture, 3. crowding: as rung 13b (`rung13b_prey_births/screen.py`, BreedingPreyMixin).
A prey that moves onto a cell with a predator is caught in the same step; prey that meet on a predator-free cell
fall under the crowding limit. Prey do not flee, eat or starve.

Variants: MU (see VARIANTS). Four arms per variant (rung 11b's). Unregistered seeds.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13c_prey_move.screen full
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np

from ..rung10_population import model as m10
from ..rung11a_grid.model import DIRECTIONS
from ..rung11b_local_births import run as r11b
from ..rung13b_prey_births import screen as s13b

RHO = 0.3
IMMIGRANTS = 5
MODES = {"smoke": (3_000, (14980,)), "full": (50_000, (14980, 14981, 14982))}
ARMS = s13b.ARMS
VARIANTS = (0.2, 0.5, 1.0)


class MovingPreyMixin(s13b.BreedingPreyMixin):
    rho = RHO
    immigrants = IMMIGRANTS
    mu = 0.2

    def __init__(self, cfg):
        super().__init__(cfg)
        self.prey_moves = 0
        self.prey_move_steps = 0

    def _draw_food(self):
        cells = np.flatnonzero(self.prey)
        if int(self.prey.max(initial=0)) > 1:
            raise RuntimeError("more than one prey on a cell before the food phase")
        if len(cells):
            movers = cells[self.food_rng.random(len(cells)) < self.mu]
            if len(movers):
                d = DIRECTIONS[self.food_rng.integers(0, 4, size=len(movers))]
                x = (movers // self.side + d[:, 0]) % self.side
                y = (movers % self.side + d[:, 1]) % self.side
                self.prey[movers] = 0
                self.prey += np.bincount(x * self.side + y, minlength=self.cells)
                self.prey_moves += len(movers)
            self.prey_move_steps += len(cells)
        return super()._draw_food()


CLASSES = {(arm, mu): type(f"Moving{r11b.ARM_CLASS[arm].__name__}", (MovingPreyMixin, r11b.ARM_CLASS[arm]),
                           {"mu": mu}) for arm in ARMS for mu in VARIANTS}


def job(task):
    arm, mu, seed, steps = task
    m10.ENERGY_MAX, m10.N_MAX = 1e9, 10**7  # pilot only, in the worker (see rung 13b's screen)
    cfg = r11b.model_config(arm, seed, steps)
    model = CLASSES[arm, mu](cfg)
    for _ in range(steps):
        model.step()
        if model.extinct_step is not None:
            break
    out = dict(arm=arm, rho=mu, m=IMMIGRANTS, seed=seed, extinct=model.extinct_step,
               prey_extinct=model.prey_extinct_step, prey_min=model.prey_min, trace=model.standing_trace,
               late=model.late, n_end=model.n_sites,
               move_share=model.prey_moves / max(model.prey_move_steps, 1))
    if model.extinct_step is None:
        model.food_per_step = 2000
        row = r11b.rung11a.build_row(model, r11b.RUNG11A_ARM[arm], seed, cfg)
        row.update(r11b.family_diagnostics(model))
        out.update({k: row[k] for k in (
            "final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency",
            "final_ALLC_frequency", "n_before_mean_late", "n_before_min", "n_before_max", "fam_r_pair_steps",
            "retention", "unpaired_share", "turnovers", "share_history", "pooled_cooperation_last_1000")})
    return out


def main() -> None:
    mode = sys.argv[1]
    steps, seeds = MODES[mode]
    tasks = [(a, mu, s, steps) for mu in VARIANTS for a in ARMS for s in seeds]
    with Pool(min(len(tasks), 16)) as pool:
        rows = pool.map(job, tasks, chunksize=1)
    print(f"Rung 13c pilot screen ({mode}): moving prey on rung 13b's rule (rho {RHO}, {IMMIGRANTS} immigrants); "
          f"{steps:,} steps; seeds {seeds}; the column 'rho' below holds MU")
    for o in rows:
        extra = f"  ALLC {o['final_ALLC_frequency']:.3f}" if o["extinct"] is None else ""
        print(s13b.line(o) + extra + f"  moved {o['move_share']:.3f}")


if __name__ == "__main__":
    main()
