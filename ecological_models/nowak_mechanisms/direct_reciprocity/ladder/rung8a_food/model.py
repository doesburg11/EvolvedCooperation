"""Rung 8a: food from the environment, on top of rung 7b's birth-cost models.

Pre-registration: ../README.md, section "Rung 8a" (agreed 2026-12-02).

`FoodMixin` comes first in the inheritance order. It changes one thing: the fixed baseline income y in the store
update is replaced by food.

- With `food_distribution` = "random", each step F = `food_per_step` units, each worth 1, are shared out: F integers
  in [0, N) are drawn from the food stream `default_rng([seed, 2])` (the shuffled control's redirect stream is
  `[seed, 1]`) after the step's turns and before the store update; individual i gets the number of units that name
  it. The store update is S <- ((1 - delta) S + food_i) + pi.
- With "even" (the explicit branch for the reproduction test), every individual gets exactly y each step, without
  draws: the step is rung 7b's, unchanged.
- The model refuses F != N x `baseline_income` (so the mean income stays y and the newborn's store y / delta = kappa
  is unchanged), a negative, non-integer or boolean F, and an unknown distribution.
- Reported: food units per strategy (strategies during the step, i.e. before the step's replacement) and the sum of
  food_i^2 over all N x steps allocations.

Everything else (eligibility, cost, draws, replacement, counters) is rung 7b's.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import (
    N_STRATEGIES,
    BirthCostStoreFailedHelpAsyncModel,
    BirthCostStoreShuffledFailedHelpAsyncModel,
)

FOOD_STREAM_KEY = 2
FOOD_DISTRIBUTIONS = ("random", "even")


class FoodMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        food = self.cfg["food_per_step"]
        distribution = self.cfg["food_distribution"]
        if isinstance(food, bool) or not isinstance(food, int) or food < 0:
            raise ValueError("food_per_step must be a non-negative integer")
        if distribution not in FOOD_DISTRIBUTIONS:
            raise ValueError(f"food_distribution must be one of {FOOD_DISTRIBUTIONS}")
        if food != self.n_sites * self.income:
            raise ValueError("food_per_step must equal n_sites x baseline_income")
        self.food_per_step = int(food)
        self.food_distribution = distribution
        self.food_rng = np.random.default_rng([int(self.cfg["random_seed"]), FOOD_STREAM_KEY])
        self.food_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.food_squared_sum = 0
        self.latest_food = np.full(self.n_sites, self.income)

    def _draw_food(self):
        if self.food_distribution == "even":
            # Rung 7b's scalar income, no draws; the food counters record y per individual (y is a whole number of
            # units whenever the counters are read: F = N y with y = 1 in every registered setting).
            self.food_by_strategy += (np.bincount(self.strategy, minlength=N_STRATEGIES)
                                      * int(round(self.income))).astype(np.int64)
            self.food_squared_sum += self.n_sites * int(round(self.income)) ** 2
            return self.income
        units = self.food_rng.integers(0, self.n_sites, size=self.food_per_step)
        counts = np.bincount(units, minlength=self.n_sites)
        self.food_by_strategy += np.bincount(self.strategy, weights=counts, minlength=N_STRATEGIES).astype(np.int64)
        self.food_squared_sum += int(np.dot(counts, counts))
        return counts.astype(float)

    def step(self) -> dict[str, float]:
        # Rung 7a's step (inherited by rung 7b) with the income replaced by the step's food.
        payoff, cooperation_rate = self._play_pair_games()
        food = self._draw_food()
        self.latest_food = np.broadcast_to(food, (self.n_sites,)).copy()
        self.store = ((1.0 - self.leak) * self.store + food) + payoff
        self.age += 1
        weight = self.leak * self.store
        self.latest_payoff = payoff.copy()
        self.latest_fitness = weight.copy()
        metrics = self._metrics(payoff, weight, cooperation_rate)
        self.history.append(metrics)
        self.pre_replacement_strategy = self.strategy.copy()
        self.young_population_sum += float(np.mean(self.age < self.young_age))
        self._apply_moran_replacement(weight)
        self.step_index += 1
        return metrics


class FoodBirthCostStoreFailedHelpAsyncModel(FoodMixin, BirthCostStoreFailedHelpAsyncModel):
    """Test, p0 and unconditional-sharing arms."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store_birth_cost"
            "_food")


class FoodBirthCostStoreShuffledFailedHelpAsyncModel(FoodMixin, BirthCostStoreShuffledFailedHelpAsyncModel):
    """Shuffled-memory control with the same food, store and birth rule."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
            "_birth_cost_food")
