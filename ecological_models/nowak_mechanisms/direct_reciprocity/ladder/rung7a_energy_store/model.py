"""Rung 7a: an energy store on top of rung 6b's bounded-memory models.

Pre-registration: ../README.md, section "Rung 7a" (agreed 2026-12-02).

`EnergyStoreMixin` comes first in the inheritance order. It changes only what the parent draw reads:

- Each individual has a store S (float, not clipped). At step 0 every store is y / delta, with y =
  `baseline_income` and delta = `store_leak`.
- `step()` is the base step with one change: after the step's turns (`_play_pair_games`, unchanged) every store is
  updated as S <- ((1 - delta) S + y) + pi, with pi the step's gift balance (rung 3's payoff: -c per own executed
  give, +b per gift received), and the parent draw uses delta S in place of `base_fitness + payoff`. The history
  entry's `mean_fitness` and `std_fitness` are those of delta S. `base_fitness` does not enter the model: the
  base constructor still reads it, only to fill `latest_fitness` before the first step, which this constructor
  overwrites with delta S.
- `_apply_moran_replacement` is the async base's, copied with the same random draws in the same order, plus: a
  replacement that changes the individual (a different parent or a mutation; the base's rule) sets the new
  individual's store to y / delta and its age to 0, and the drawn parent is recorded for the adjustment-period
  diagnostic. An unmutated offspring on its parent's own site keeps store and age.
- Age is the number of store updates completed since the last replacement that changed the individual (founders
  from step 0). At each parent draw (after the step's store update) the model counts whether the parent's age is
  below `ln 10 / delta` rounded up (230 at delta = 0.01) and adds the population share below that age.

With delta = 1: (1 - 1) S = 0 for any finite S, so delta S = y + pi, bit for bit rung 6b's
`base_fitness + payoff` when y = base_fitness, and the classes reproduce rung 6b's runs exactly.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_NAMES,
)

from ..rung6b_bounded_memory.model import BoundedMemoryFailedHelpAsyncModel, BoundedShuffledFailedHelpAsyncModel


def adjustment_age(delta: float) -> int:
    """Smallest age a at which a constant income has completed at least 90% of the adjustment of delta S:
    1 - (1 - delta)^a >= 0.9. 230 at delta = 0.01; 1 at delta = 1."""
    if delta >= 1.0:
        return 1
    return math.ceil(math.log(0.1) / math.log1p(-delta) - 1e-12)


class EnergyStoreMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        delta = self.cfg["store_leak"]
        income = self.cfg["baseline_income"]
        if isinstance(delta, bool) or not isinstance(delta, (int, float)) or not math.isfinite(delta) \
                or not 0.0 < delta <= 1.0:
            raise ValueError("store_leak must be a finite number in (0, 1]")
        if isinstance(income, bool) or not isinstance(income, (int, float)) or not math.isfinite(income):
            raise ValueError("baseline_income must be a finite number")
        self.leak = float(delta)
        self.income = float(income)
        self.newborn_store = self.income / self.leak
        if not math.isfinite(self.newborn_store) or not math.isfinite(adjustment_age(self.leak)):
            raise ValueError("baseline_income / store_leak must be a finite number")
        self.store = np.full(self.n_sites, self.newborn_store, dtype=float)
        self.age = np.zeros(self.n_sites, dtype=np.int64)
        self.young_age = adjustment_age(self.leak)
        self.latest_fitness = self.leak * self.store
        # Reported diagnostics.
        self.parent_draws = 0
        self.young_parent_draws = 0
        self.young_population_sum = 0.0
        self.last_parent = -1
        self.pre_replacement_strategy = self.strategy.copy()

    def step(self) -> dict[str, float]:
        payoff, cooperation_rate = self._play_pair_games()
        self.store = ((1.0 - self.leak) * self.store + self.income) + payoff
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

    def _apply_moran_replacement(self, fitness: np.ndarray) -> None:
        # The async base's replacement (same draws, same order), plus the store, age and parent record.
        parent_probabilities = self._global_softmax_probabilities(fitness)
        parent = int(self.rng.choice(self.n_sites, p=parent_probabilities))
        death = int(self.rng.integers(0, self.n_sites))
        self.last_parent = parent
        self.parent_draws += 1
        self.young_parent_draws += int(self.age[parent] < self.young_age)

        inherited_strategy = int(self.strategy[parent])
        mutated = self.rng.random() < float(self.cfg["mutation_rate"])
        if mutated:
            offset = int(self.rng.integers(1, len(STRATEGY_NAMES)))
            inherited_strategy = (inherited_strategy + offset) % len(STRATEGY_NAMES)

        replacement_changed_identity = parent != death or mutated
        self.strategy[death] = inherited_strategy
        self.lineage[death] = self.lineage[parent]

        if not replacement_changed_identity:
            return

        self.store[death] = self.newborn_store
        self.age[death] = 0
        self._reset_death_site_memory(death)  # rung 6b requires reset_memory_on_replacement = True


class StoreBoundedMemoryFailedHelpAsyncModel(EnergyStoreMixin, BoundedMemoryFailedHelpAsyncModel):
    """Test and p0 arms."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store"


class StoreBoundedShuffledFailedHelpAsyncModel(EnergyStoreMixin, BoundedShuffledFailedHelpAsyncModel):
    """Shuffled-memory control with the same store."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
