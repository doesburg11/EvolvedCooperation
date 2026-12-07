"""Rung 13a: prey as food, on top of rung 11b's models.

Pre-registration: ../README.md, section "Rung 13a" (agreed 2026-12-07).

`PreyMixin` replaces one rule of rung 11b: the food of a step. Rung 11b deals K = F / L catches of L units to random
living individuals (rung 8b's draw). Here the K catches appear as prey on the cells of the grid:

1. arrival: K cell indices are drawn uniformly with replacement from the food stream (one call) and one prey is
   added to each drawn cell;
2. capture: for every cell that holds prey and at least one individual (a predator), in increasing cell index, one
   food-stream call draws for each prey a uniformly random predator on the cell (with replacement; predators in
   index order); each draw gives that predator L units; the cell's prey become zero. Cells without predators keep
   their prey.

The food phase is where rung 10 has it: after the turns, with the positions of that step (after the step's movement
and matching), before the store update. All cells start without prey; there is no cap. Prey do not move, breed, eat
or die. A cell's index is x * side + y. This is the "packets" rule of rung 12's pilot (`rung12_grass/screen.py`).

Rung 10's per-step check "exactly F units" cannot hold; it is satisfied by setting `food_per_step` to the units
caught in the step, and replaced by the prey balance checked here every step: prey appeared so far = prey caught so
far + prey standing, no cell with a predator holds prey after the food phase, and the units handed out in the step
= L x prey caught in the step. The inherited whole-unit counters (`food_by_strategy`, `food_squared_sum`) are kept
up to date.

Counters (integer sums over the run unless stated): prey appeared, prey caught (also over the last 10,000 steps),
prey standing after the food phase summed over steps (whole run and late), individual-steps with a catch, and the
sum over prey caught of the number of predators on the cell.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung11b_local_births import model as m11b

FOOD_SOURCE = "prey"


class PreyMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        if self.cfg["food_source"] != FOOD_SOURCE:
            raise ValueError(f"food_source must be {FOOD_SOURCE!r}")
        self.cells = self.side * self.side
        self.prey_per_step = int(self.catches_per_step)  # K = F / L
        self.prey_value = int(self.catch_size)  # L
        self.prey = np.zeros(self.cells, dtype=np.int64)
        self.prey_appeared = 0
        self.prey_caught = 0
        self.prey_caught_late = 0
        self.prey_standing_sum = 0
        self.prey_standing_sum_late = 0
        self.prey_predator_weighted = 0
        self.fed_individual_steps = 0
        self.prey_food_steps = 0
        self.prey_late_steps = 0

    def _draw_food(self):
        n = self.n_sites
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        if self.prey.shape != (self.cells,) or self.prey.dtype != np.int64 or int(self.prey.min()) < 0 \
                or int(self.prey.sum()) != self.prey_appeared - self.prey_caught:
            raise RuntimeError(f"invalid prey state before the food phase at step {self.step_index}: no verdict")
        draws = self.food_rng.integers(0, self.cells, size=self.prey_per_step)
        self.prey += np.bincount(draws, minlength=self.cells)
        self.prey_appeared += self.prey_per_step
        order = np.argsort(cell, kind="stable")
        starts = np.concatenate([[0], np.cumsum(occupants)])
        catches = np.zeros(n, dtype=np.int64)
        caught = 0
        weighted = 0
        for c in np.flatnonzero((self.prey > 0) & (occupants > 0)):
            members = order[starts[c]:starts[c + 1]]
            k = int(self.prey[c])
            winners = members[self.food_rng.integers(0, len(members), size=k)]
            np.add.at(catches, winners, 1)
            caught += k
            weighted += k * len(members)
            self.prey[c] = 0
        units = catches * self.prey_value
        total = int(units.sum())
        standing = int(self.prey.sum())
        self.prey_caught += caught
        if len(units) != n or int(catches.sum()) != caught or total != self.prey_value * caught \
                or self.prey_appeared != self.prey_caught + standing or int(self.prey.min()) < 0 \
                or int(self.prey[occupants > 0].sum()) != 0:
            raise RuntimeError(f"prey balance violated at step {self.step_index}: no verdict")
        self.prey_standing_sum += standing
        self.prey_predator_weighted += weighted
        self.fed_individual_steps += int(np.count_nonzero(catches))
        self.food_by_strategy += np.bincount(self.strategy, weights=units, minlength=N_STRATEGIES).astype(np.int64)
        self.food_squared_sum += int(np.dot(units, units))
        self.prey_food_steps += 1
        if self.step_index >= self.late_start:
            self.prey_caught_late += caught
            self.prey_standing_sum_late += standing
            self.prey_late_steps += 1
        self.food_per_step = total  # rung 10's fixed-inflow check is replaced by the balance above
        return units.astype(float)


class PreyGridTest(PreyMixin, m11b.GridTest):
    """Test arm, random births, prey as food."""


class PreyGridShuffled(PreyMixin, m11b.GridShuffled):
    """Shuffled-memory control, random births, prey as food."""


class PreyLocalTest(PreyMixin, m11b.LocalTest):
    """Test arm, parent-cell births, prey as food."""


class PreyLocalShuffled(PreyMixin, m11b.LocalShuffled):
    """Shuffled-memory control, parent-cell births, prey as food."""
