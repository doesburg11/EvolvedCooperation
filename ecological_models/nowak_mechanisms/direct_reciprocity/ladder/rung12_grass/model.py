"""Rung 12: food from local renewable grass, on top of rung 11b's models.

Pre-registration: ../README.md, section "Rung 12" (agreed 2026-12-07).

`GrassMixin` replaces one rule of rung 11b: the food of a step. Rung 11b deals F / L catches of L units to random
living individuals (rung 8b's draw). Here every cell of the grid holds grass:

1. regrowth: every cell gains g = F / (side x side) units, up to `grass_cap` (F = `food_per_step`, so the possible
   regrowth of a step is rung 11b's inflow; what exceeds the cap is lost);
2. grazing: on every cell with at least one individual, all of the cell's grass is eaten, split equally among the
   individuals on it; the cell's grass becomes 0. Cells without individuals keep their grass.

The food phase is where rung 10 has it: after the turns, with the positions of that step (after the step's movement
and matching), before the store update. All cells start empty. The rule makes no random draws; the food stream is
not used. A cell's index is x * side + y.

Rung 10's per-step check "exactly F units" cannot hold; it is satisfied by setting `food_per_step` to the amount
eaten in the step, and replaced by the grass balance checked here every step: grass before + regrowth - eaten =
grass after (residual at most GRASS_TOL), every cell in [0, cap] before regrowth and after grazing, the food handed
out equals the grass removed, and every living individual eats a positive amount (g > 0).
The inherited integer food counters (`food_by_strategy`, `food_squared_sum`) are not used and stay 0; the float
counters below replace them.

Counters (float sums over the run unless stated): regrowth kept (`grass_grown`), regrowth lost at the cap
(`grass_lost`), eaten (`grass_eaten`, also over the last 10,000 steps and by the eater's strategy), standing grass
after the food phase summed over steps (whole run and late), individual-steps with food > 0, and the sum over
occupied cells of grass eaten x occupants (for the mean number of occupants per unit eaten).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung11b_local_births import model as m11b

FOOD_SOURCE = "grass"
GRASS_TOL = 1e-6


class GrassMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        cap = self.cfg["grass_cap"]
        if self.cfg["food_source"] != FOOD_SOURCE:
            raise ValueError(f"food_source must be {FOOD_SOURCE!r}")
        if isinstance(cap, bool) or not isinstance(cap, (int, float)) or not (math.isfinite(cap) and cap > 0.0):
            raise ValueError("grass_cap must be a finite number > 0")
        self.grass_cap = float(cap)
        self.cells = self.side * self.side
        self.potential_per_step = int(self.food_per_step)  # F; `food_per_step` is overwritten every step
        self.regrowth = self.potential_per_step / self.cells
        self.grass = np.zeros(self.cells)
        self.grass_grown = 0.0
        self.grass_lost = 0.0
        self.grass_eaten = 0.0
        self.grass_eaten_late = 0.0
        self.grass_standing_sum = 0.0
        self.grass_standing_sum_late = 0.0
        self.grass_eaten_by_strategy = np.zeros(N_STRATEGIES)
        self.grass_occupant_weighted = 0.0
        self.fed_individual_steps = 0
        self.grass_food_steps = 0
        self.grass_late_steps = 0
        self.grass_residual_max = 0.0

    def _draw_food(self):
        n = self.n_sites
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        if len(self.grass) != self.cells or not (np.isfinite(self.grass).all() and float(self.grass.min()) >= 0.0
                                                 and float(self.grass.max()) <= self.grass_cap):
            raise RuntimeError(f"grass outside [0, cap] before regrowth at step {self.step_index}: no verdict")
        before = float(self.grass.sum())
        grass = np.minimum(self.grass + self.regrowth, self.grass_cap)
        grown = float(grass.sum()) - before
        occupied = occupants > 0
        removed = float(grass[occupied].sum())
        food = grass[cell] / occupants[cell]
        self.grass_occupant_weighted += float(np.dot(grass[occupied], occupants[occupied]))
        grass[occupied] = 0.0
        self.grass = grass
        total = float(np.sum(food))
        after = float(grass.sum())
        residual = max(abs(before + grown - total - after), abs(total - removed))
        self.grass_residual_max = max(self.grass_residual_max, residual)
        # With g > 0 every occupied cell holds at least g, so every living individual eats a positive amount.
        if len(food) != n or residual > GRASS_TOL or not (float(grass.min()) >= 0.0
                                                          and float(grass.max()) <= self.grass_cap) \
                or not (np.isfinite(food).all() and float(food.min()) > 0.0 and total >= self.regrowth - GRASS_TOL
                        and -GRASS_TOL <= grown <= self.potential_per_step + GRASS_TOL):
            raise RuntimeError(f"grass balance violated at step {self.step_index} (residual {residual}): no verdict")
        self.grass_grown += grown
        self.grass_lost += self.potential_per_step - grown
        self.grass_eaten += total
        self.grass_standing_sum += after
        self.grass_eaten_by_strategy += np.bincount(self.strategy, weights=food, minlength=N_STRATEGIES)
        self.fed_individual_steps += int(np.count_nonzero(food > 0.0))
        self.grass_food_steps += 1
        if self.step_index >= self.late_start:
            self.grass_eaten_late += total
            self.grass_standing_sum_late += after
            self.grass_late_steps += 1
        self.food_per_step = total  # rung 10's fixed-inflow check is replaced by the balance above
        return food


class GrassGridTest(GrassMixin, m11b.GridTest):
    """Test arm, random births, food from grass."""


class GrassGridShuffled(GrassMixin, m11b.GridShuffled):
    """Shuffled-memory control, random births, food from grass."""


class GrassLocalTest(GrassMixin, m11b.LocalTest):
    """Test arm, parent-cell births, food from grass."""


class GrassLocalShuffled(GrassMixin, m11b.LocalShuffled):
    """Shuffled-memory control, parent-cell births, food from grass."""
