"""Rung 8b: lumpy food, on top of rung 8a's food models.

Pre-registration: ../README.md, section "Rung 8b" (agreed 2026-12-03).

`LumpyFoodMixin` comes first in the inheritance order. It changes one thing: with `food_distribution` = "random",
the F = `food_per_step` units of a step arrive as K = F / L catches of L = `catch_size` units each. Each step K
integers in [0, N) are drawn from rung 8a's food stream `default_rng([seed, 2])` (after the turns, before the store
update); individual i gets L times the number of draws that name it. With L = 1 this is rung 8a's draw exactly.
The model refuses an L that is not a positive integer, a boolean, or one that does not divide F, and an L other
than 1 with "even" food (that branch has no catches).

Also kept (no random numbers):
- Stores at gifts: for every executed give, the store of the donor and of the actual recipient (in the shuffled
  class the partner who receives the gift, not the individual whose record the redirected read used) at the start
  of the step (the store is updated only after the step's turns). Kept: the count, the sums of S_donor,
  S_recipient, their squares and their product, the number of gifts with either store outside [0, 1,000), the
  minimum and maximum donor and recipient store, and a 42 x 42 joint histogram (bins of 25 store units: index 0
  below 0, 1-40 for [0, 1,000), 41 at 1,000 or above; rows donor, columns recipient).
- Thinned history: the five strategy shares after the replacement of every step whose number (1-based) is a
  multiple of 1,000.

Everything else (turns, eligibility, cost, draws, replacement, counters) is rung 8a's.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung8a_food.model import FoodBirthCostStoreFailedHelpAsyncModel, FoodBirthCostStoreShuffledFailedHelpAsyncModel

BIN_WIDTH = 25.0
BIN_TOP = 1000.0
N_BINS = 42  # one below 0, 40 for [0, 1,000), one at 1,000 or above
HISTORY_EVERY = 1000


def store_bins(store: np.ndarray) -> np.ndarray:
    """Bin index per store value: 0 below 0, 1 + floor(S / 25) in [0, 1,000), 41 at 1,000 or above."""
    store = np.asarray(store, dtype=float)
    inner = np.clip(np.floor(store / BIN_WIDTH).astype(np.int64) + 1, 1, N_BINS - 2)
    return np.where(store < 0.0, 0, np.where(store >= BIN_TOP, N_BINS - 1, inner))


class LumpyFoodMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        catch = self.cfg["catch_size"]
        if isinstance(catch, bool) or not isinstance(catch, int) or catch <= 0:
            raise ValueError("catch_size must be a positive integer")
        if self.food_per_step % catch != 0:
            raise ValueError("catch_size must divide food_per_step")
        if self.food_distribution == "even" and catch != 1:
            raise ValueError("catch_size must be 1 with even food")
        self.catch_size = int(catch)
        self.catches_per_step = self.food_per_step // self.catch_size
        # Stores at gifts.
        self.gift_count = 0
        self.gift_donor_sum = 0.0
        self.gift_recipient_sum = 0.0
        self.gift_donor_sq_sum = 0.0
        self.gift_recipient_sq_sum = 0.0
        self.gift_product_sum = 0.0
        self.gift_outside_count = 0
        self.gift_donor_min = np.inf
        self.gift_donor_max = -np.inf
        self.gift_recipient_min = np.inf
        self.gift_recipient_max = -np.inf
        self.gift_histogram = np.zeros((N_BINS, N_BINS), dtype=np.int64)
        # Thinned history: (step number, five shares after that step's replacement).
        self.share_history: list[tuple[int, list[float]]] = []

    def _draw_food(self):
        if self.food_distribution == "even":
            return super()._draw_food()  # rung 8a's branch (rung 7b's income), L = 1 enforced above
        draws = self.food_rng.integers(0, self.n_sites, size=self.catches_per_step)
        counts = np.bincount(draws, minlength=self.n_sites) * self.catch_size
        self.food_by_strategy += np.bincount(self.strategy, weights=counts, minlength=N_STRATEGIES).astype(np.int64)
        self.food_squared_sum += int(np.dot(counts, counts))
        return counts.astype(float)

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        if acts:
            donors, recipients, executed = (np.array(column) for column in zip(*acts))
            gave = executed == COOPERATE
            if gave.any():
                d = self.store[donors[gave]].astype(float)
                r = self.store[recipients[gave]].astype(float)
                self.gift_count += int(gave.sum())
                self.gift_donor_sum += float(d.sum())
                self.gift_recipient_sum += float(r.sum())
                self.gift_donor_sq_sum += float(np.dot(d, d))
                self.gift_recipient_sq_sum += float(np.dot(r, r))
                self.gift_product_sum += float(np.dot(d, r))
                outside = (d < 0.0) | (d >= BIN_TOP) | (r < 0.0) | (r >= BIN_TOP)
                self.gift_outside_count += int(outside.sum())
                self.gift_donor_min = min(self.gift_donor_min, float(d.min()))
                self.gift_donor_max = max(self.gift_donor_max, float(d.max()))
                self.gift_recipient_min = min(self.gift_recipient_min, float(r.min()))
                self.gift_recipient_max = max(self.gift_recipient_max, float(r.max()))
                np.add.at(self.gift_histogram, (store_bins(d), store_bins(r)), 1)
        super()._after_turn(acts)

    def step(self) -> dict[str, float]:
        metrics = super().step()
        if self.step_index % HISTORY_EVERY == 0:
            shares = np.bincount(self.strategy, minlength=N_STRATEGIES) / self.n_sites
            self.share_history.append((int(self.step_index), [float(x) for x in shares]))
        return metrics


class LumpyFoodBirthCostStoreFailedHelpAsyncModel(LumpyFoodMixin, FoodBirthCostStoreFailedHelpAsyncModel):
    """Test, p0 and unconditional-sharing arms."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store_birth_cost"
            "_lumpy_food")


class LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel(LumpyFoodMixin,
                                                          FoodBirthCostStoreShuffledFailedHelpAsyncModel):
    """Shuffled-memory control with the same lumpy food, store and birth rule."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
            "_birth_cost_lumpy_food")
