"""Rung 13c: prey that move, on top of rung 13b's models (prey that breed).

Pre-registration: ../README.md, section "Rung 13c" (agreed 2026-12-08).

`PreyMoveMixin` adds one rule to rung 13b: prey move. A step's food phase (rung 10's place: after the turns, with
the positions of that step, before the store update):

0. movement (new): the cells that hold a prey are taken in increasing cell index (after the previous step's
   crowding every cell holds at most one). One food-stream call draws a uniform for each of them (no call when no
   prey stands). The prey with a uniform below `prey_move_probability` move: one food-stream call draws a
   direction for each mover (no call without movers; rung 11a's DIRECTIONS, torus), and each mover is taken from
   its cell and added to the neighbouring cell;
1. births and immigrants, 2. capture, 3. crowding: exactly as rung 13b (the code below repeats rung 13b's
   `_draw_food` from its births on; rung 13b's method cannot be called because it requires at most one prey per
   cell at its start, and movement may bring several prey onto a cell).

A cell's index is x * side + y. Predators move at the start of the step and prey before capture, so a prey that
moves onto a cell with a predator is caught in the same step, and a prey that moves off a cell onto which a
predator has just stepped is not caught there. This is the rule of `screen.py` (the pilot).

Checks every step: rung 13b's, with at most one prey per cell required before the movement and after the
crowding (several may share a cell in between); movement leaves the number of prey unchanged; every mover ends on
a cell at distance 1 from its own. Bounds on the total store and on N: rung 13b's (movement does not change the
number of prey, so its derivation holds), enforced by rung 13b's `_demography`.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung11a_grid.model import DIRECTIONS
from ..rung13b_prey_births import model as m13b

FOOD_SOURCE = "prey_births_move"
ENERGY_BOUND = m13b.ENERGY_BOUND
N_BOUND = m13b.N_BOUND


class PreyMoveMixin:
    def __init__(self, cfg: dict[str, Any]):
        if cfg["food_source"] != FOOD_SOURCE:
            raise ValueError(f"food_source must be {FOOD_SOURCE!r}")
        mu = cfg["prey_move_probability"]
        if isinstance(mu, bool) or not isinstance(mu, (int, float)) or not 0.0 <= mu <= 1.0:
            raise ValueError("prey_move_probability must be in [0, 1]")
        # Rung 13b's mixin accepts only its own food source; everything else it does is wanted here.
        super().__init__({**cfg, "food_source": m13b.FOOD_SOURCE})
        self.cfg["food_source"] = FOOD_SOURCE
        self.prey_move_probability = float(mu)
        self.prey_move_steps = 0          # prey-steps: prey standing before the movement, summed over steps
        self.prey_move_steps_late = 0
        self.prey_moves = 0
        self.prey_moves_late = 0
        self.prey_caught_after_move = 0   # movers that ended on a cell with a predator (caught in that step)
        self.prey_caught_after_move_late = 0

    def _move_prey(self, occupants: np.ndarray) -> None:
        late = self.step_index >= self.late_start
        cells = np.flatnonzero(self.prey)
        standing = len(cells)
        self.prey_move_steps += standing
        if late:
            self.prey_move_steps_late += standing
        if not standing:
            return
        movers = cells[self.food_rng.random(standing) < self.prey_move_probability]
        if not len(movers):
            return
        d = DIRECTIONS[self.food_rng.integers(0, 4, size=len(movers))]
        x0, y0 = movers // self.side, movers % self.side
        x1, y1 = (x0 + d[:, 0]) % self.side, (y0 + d[:, 1]) % self.side
        dx, dy = np.abs(x1 - x0), np.abs(y1 - y0)
        distance = np.minimum(dx, self.side - dx) + np.minimum(dy, self.side - dy)
        target = x1 * self.side + y1
        self.prey[movers] = 0
        self.prey += np.bincount(target, minlength=self.cells)
        on_predator = int(np.count_nonzero(occupants[target] > 0))
        if not (distance == 1).all() or int(self.prey.sum()) != standing or int(self.prey.min()) < 0 \
                or self.prey.shape != (self.cells,):
            raise RuntimeError(f"invalid prey movement at step {self.step_index}: no verdict")
        self.prey_moves += len(movers)
        self.prey_caught_after_move += on_predator
        if late:
            self.prey_moves_late += len(movers)
            self.prey_caught_after_move_late += on_predator

    def _draw_food(self):
        n = self.n_sites
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        standing = int(self.prey.sum()) if self.prey.shape == (self.cells,) else -1
        if self.prey.shape != (self.cells,) or self.prey.dtype != np.int64 or int(self.prey.min()) < 0 \
                or int(self.prey.max()) > 1 \
                or standing != self.prey_appeared - self.prey_caught - self.prey_lost:
            raise RuntimeError(f"invalid prey state before the food phase at step {self.step_index}: no verdict")
        self._move_prey(occupants)
        # From here on: rung 13b's `_draw_food` after its opening check.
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
                or int(self.prey[occupants > 0].sum()) != 0 \
                or self.prey_moves > self.prey_move_steps \
                or self.prey_caught_after_move > min(self.prey_moves, self.prey_caught):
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


class PreyMoveGridTest(PreyMoveMixin, m13b.PreyBirthsGridTest):
    """Test arm, random births, prey that breed and move."""


class PreyMoveGridShuffled(PreyMoveMixin, m13b.PreyBirthsGridShuffled):
    """Shuffled-memory control, random births, prey that breed and move."""


class PreyMoveLocalTest(PreyMoveMixin, m13b.PreyBirthsLocalTest):
    """Test arm, parent-cell births, prey that breed and move."""


class PreyMoveLocalShuffled(PreyMoveMixin, m13b.PreyBirthsLocalShuffled):
    """Shuffled-memory control, parent-cell births, prey that breed and move."""
