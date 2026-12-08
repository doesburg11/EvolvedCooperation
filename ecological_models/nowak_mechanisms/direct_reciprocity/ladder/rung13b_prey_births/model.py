"""Rung 13b: prey that breed, on top of rung 11b's models (rung 13a's capture rule).

Pre-registration: ../README.md, section "Rung 13b" (agreed 2026-12-07).

`PreyBirthsMixin` replaces one rule of rung 13a: how many prey appear. Rung 13a adds 100 prey per step on uniformly
random cells. Here prey come from prey, plus a trickle of immigrants. Before the first step `prey_start` prey are
placed on distinct cells (food stream, one call without replacement). A step's food phase (rung 10's place: after
the turns, with the positions of that step, before the store update):

1. births: with S the prey standing, B ~ Binomial(S, `prey_birth_rate`) from the food stream (one call; no call
   when S = 0); B + `prey_immigrants` cell indices are drawn uniformly with replacement from the food stream (one
   call) and one prey is added to each drawn cell;
2. capture, exactly as rung 13a: for every cell that holds prey and at least one individual (a predator), in
   increasing cell index, one food-stream call draws for each prey a uniformly random predator on the cell (with
   replacement; predators in index order); each draw gives that predator L units; the cell's prey become zero;
3. crowding: every cell that still holds more than one prey (these have no predator) is set to one; the excess is
   lost.

Prey do not move, eat or starve. A cell's index is x * side + y. This is the rule of `screen.py` (the pilot).

Checks every step: prey appeared so far (start, births, immigrants) = caught + lost + standing; no cell with a
predator holds prey and no cell holds more than one prey after the food phase; units handed out = L x prey caught.
Rung 10's per-step check "exactly F units" is satisfied by setting `food_per_step` to the units caught in the step.

Rung 10's bounds (total store <= 200,000 and N <= 8,000) follow from an inflow of 2,000 units per step and do not
hold here. After crowding at most `cells` prey stand, so at most 2 x cells + immigrants prey can be caught in a
step; with E(t+1) <= 0.99 E(t) + L x that number the total store stays at or below ENERGY_BOUND = 3,610,000, and
since every living individual holds at least 25, N <= N_BOUND = 144,400. Rung 10's `_demography` reads its two
bounds from module constants; they are swapped for these two during that call only and restored afterwards, so
earlier rungs' models and setup checks see their own values.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung10_population import model as m10
from ..rung11b_local_births import model as m11b

FOOD_SOURCE = "prey_births"
ENERGY_BOUND = 3_610_000.0
N_BOUND = 144_400


class PreyBirthsMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        if self.cfg["food_source"] != FOOD_SOURCE:
            raise ValueError(f"food_source must be {FOOD_SOURCE!r}")
        self.cells = self.side * self.side
        self.prey_value = int(self.catch_size)  # L
        self.prey_birth_rate = float(self.cfg["prey_birth_rate"])
        self.prey_immigrants = int(self.cfg["prey_immigrants"])
        self.prey_start = int(self.cfg["prey_start"])
        if not (0.0 <= self.prey_birth_rate <= 1.0 and self.prey_immigrants >= 0
                and 0 <= self.prey_start <= self.cells):
            raise ValueError("invalid prey parameters")
        max_inflow = self.prey_value * (2 * self.cells + self.prey_immigrants)
        if max(max_inflow / self.leak, float(self.store.sum())) > ENERGY_BOUND * (1.0 + m10.ENERGY_TOL) \
                or ENERGY_BOUND / self.sigma > N_BOUND * (1.0 + 1e-12):
            raise ValueError("the bounds on the total store and on N do not follow for this configuration")
        self.prey = np.zeros(self.cells, dtype=np.int64)
        if self.prey_start:
            self.prey[self.food_rng.choice(self.cells, size=self.prey_start, replace=False)] = 1
        self.prey_appeared = self.prey_start
        self.prey_born = 0
        self.prey_born_late = 0
        self.prey_immigrated = 0
        self.prey_caught = 0
        self.prey_caught_late = 0
        self.prey_lost = 0
        self.prey_lost_late = 0
        self.prey_standing_sum = 0
        self.prey_standing_sum_late = 0
        self.prey_predator_weighted = 0
        self.fed_individual_steps = 0
        self.prey_food_steps = 0
        self.prey_late_steps = 0
        self.prey_first_zero_step = None  # first step (index) after whose food phase no prey stood
        self.prey_zero_steps = 0
        self.prey_standing_min = self.prey_start
        self.prey_standing_max = self.prey_start
        self.store_total_max = float(self.store.sum())

    def _draw_food(self):
        n = self.n_sites
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        standing = int(self.prey.sum())
        if self.prey.shape != (self.cells,) or self.prey.dtype != np.int64 or int(self.prey.min()) < 0 \
                or int(self.prey.max()) > 1 \
                or standing != self.prey_appeared - self.prey_caught - self.prey_lost:
            raise RuntimeError(f"invalid prey state before the food phase at step {self.step_index}: no verdict")
        born = int(self.food_rng.binomial(standing, self.prey_birth_rate)) if standing else 0
        arrivals = born + self.prey_immigrants
        if arrivals:
            self.prey += np.bincount(self.food_rng.integers(0, self.cells, size=arrivals), minlength=self.cells)
        self.prey_appeared += arrivals
        self.prey_born += born
        self.prey_immigrated += self.prey_immigrants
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
        lost = int(np.sum(np.maximum(self.prey - 1, 0)))
        np.minimum(self.prey, 1, out=self.prey)
        units = catches * self.prey_value
        total = int(units.sum())
        left = int(self.prey.sum())
        self.prey_caught += caught
        self.prey_lost += lost
        if len(units) != n or int(catches.sum()) != caught or total != self.prey_value * caught \
                or born > standing or caught + lost + left != standing + arrivals \
                or self.prey_appeared != self.prey_caught + self.prey_lost + left \
                or self.prey_appeared != self.prey_start + self.prey_born + self.prey_immigrated \
                or int(self.prey.min()) < 0 or int(self.prey.max()) > 1 \
                or int(self.prey[occupants > 0].sum()) != 0:
            raise RuntimeError(f"prey balance violated at step {self.step_index}: no verdict")
        self.prey_standing_sum += left
        self.prey_predator_weighted += weighted
        self.fed_individual_steps += int(np.count_nonzero(catches))
        self.food_by_strategy += np.bincount(self.strategy, weights=units, minlength=N_STRATEGIES).astype(np.int64)
        self.food_squared_sum += int(np.dot(units, units))
        self.prey_food_steps += 1
        self.prey_standing_min = min(self.prey_standing_min, left)
        self.prey_standing_max = max(self.prey_standing_max, left)
        if left == 0:
            self.prey_zero_steps += 1
            if self.prey_first_zero_step is None:
                self.prey_first_zero_step = self.step_index
        if self.step_index >= self.late_start:
            self.prey_born_late += born
            self.prey_caught_late += caught
            self.prey_lost_late += lost
            self.prey_standing_sum_late += left
            self.prey_late_steps += 1
        self.food_per_step = total  # rung 10's fixed-inflow check is replaced by the balance above
        return units.astype(float)

    def _demography(self):
        # Rung 10's checks on N and on the total store, with this rung's bounds (see the module text).
        old = (m10.N_MAX, m10.ENERGY_MAX)
        m10.N_MAX, m10.ENERGY_MAX = N_BOUND, ENERGY_BOUND
        try:
            super()._demography()
        finally:
            m10.N_MAX, m10.ENERGY_MAX = old
        if self.extinct_step is None:
            self.store_total_max = max(self.store_total_max, float(self.store.sum()))


class PreyBirthsGridTest(PreyBirthsMixin, m11b.GridTest):
    """Test arm, random births, prey that breed."""


class PreyBirthsGridShuffled(PreyBirthsMixin, m11b.GridShuffled):
    """Shuffled-memory control, random births, prey that breed."""


class PreyBirthsLocalTest(PreyBirthsMixin, m11b.LocalTest):
    """Test arm, parent-cell births, prey that breed."""


class PreyBirthsLocalShuffled(PreyBirthsMixin, m11b.LocalShuffled):
    """Shuffled-memory control, parent-cell births, prey that breed."""
