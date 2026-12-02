"""Rung 7b: births that need energy, on top of rung 7a's energy-store models.

Pre-registration: ../README.md, section "Rung 7b" (agreed 2026-12-02).

`BirthCostMixin` comes first in the inheritance order. With kappa = `birth_cost` > 0:

- At the parent draw (after the step's store update) only individuals with S >= kappa are eligible. The parent is
  drawn with the centered softmax over the eligible individuals' delta S (probability 0 for the others), with the
  same single `choice` draw as rung 7a. If nobody is eligible (a fallback draw), the parent is drawn with rung
  7a's weights over everyone.
- The death draw and the mutation draw follow, unchanged. A replacement that changes the individual (a different
  parent, or a mutant on its parent's own site) is a birth. After an eligible draw it is funded: the parent's store
  drops by kappa before the death site is overwritten (so a mutant on its parent's own site pays and is then
  replaced). After a fallback draw it is unfunded (no cost). The newborn's store is y / delta and its age 0, as in
  rung 7a. An unmutated offspring on its parent's own site is not a birth: no cost, store and age kept.
- Every draw falls in one of four counted categories: funded birth, unfunded birth, self-replacement after an
  eligible draw, self-replacement after a fallback draw.

kappa = 0 is an explicit branch: the replacement is rung 7a's, unchanged, and the birth counters and barred shares
are not kept. The donor-energy counts (gives and receipts per strategy, individual-steps per strategy) are kept
in both branches; they draw no random numbers.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7a_energy_store.model import (
    StoreBoundedMemoryFailedHelpAsyncModel,
    StoreBoundedShuffledFailedHelpAsyncModel,
)

LATE_WINDOW = 10_000  # barred shares are also reported over the last 10,000 steps

N_STRATEGIES = len(STRATEGY_NAMES)


class BirthCostMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        kappa = self.cfg["birth_cost"]
        if isinstance(kappa, bool) or not isinstance(kappa, (int, float)) or not math.isfinite(kappa) or kappa < 0:
            raise ValueError("birth_cost must be a finite number >= 0")
        self.kappa = float(kappa)
        self.late_start = int(self.cfg["simulation_steps"]) - LATE_WINDOW
        # Draw categories (kappa > 0 only).
        self.funded_births = 0
        self.unfunded_births = 0
        self.self_replacements_eligible = 0
        self.self_replacements_fallback = 0
        self.no_eligible_draws = 0
        self.funded_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        # Barred shares at the parent draw (kappa > 0 only): barred and present individual-draws per strategy.
        self.barred_draws = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.present_draws = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.barred_draws_late = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.present_draws_late = np.zeros(N_STRATEGIES, dtype=np.int64)
        # Donor energy (both branches): executed gives by donor strategy, gifts received by recipient strategy,
        # individual-steps per strategy (strategies during the step's turns).
        self.gives_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.received_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.individual_steps = np.zeros(N_STRATEGIES, dtype=np.int64)

    # --- donor energy ---------------------------------------------------------------------------------------------

    def _play_pair_games(self):
        self.individual_steps += np.bincount(self.strategy, minlength=N_STRATEGIES)
        return super()._play_pair_games()

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        if acts:
            donors, recipients, executed = (np.array(column) for column in zip(*acts))
            gave = executed == COOPERATE
            self.gives_by_strategy += np.bincount(self.strategy[donors[gave]], minlength=N_STRATEGIES)
            self.received_by_strategy += np.bincount(self.strategy[recipients[gave]], minlength=N_STRATEGIES)
        super()._after_turn(acts)

    # --- replacement ----------------------------------------------------------------------------------------------

    def _apply_moran_replacement(self, fitness: np.ndarray) -> None:
        if self.kappa == 0.0:
            super()._apply_moran_replacement(fitness)  # rung 7a, unchanged
            return

        eligible = self.store >= self.kappa
        present = np.bincount(self.strategy, minlength=N_STRATEGIES)
        barred = np.bincount(self.strategy[~eligible], minlength=N_STRATEGIES)
        self.present_draws += present
        self.barred_draws += barred
        if self.step_index >= self.late_start:
            self.present_draws_late += present
            self.barred_draws_late += barred

        fallback = not bool(eligible.any())
        if fallback:
            self.no_eligible_draws += 1
            parent_probabilities = self._global_softmax_probabilities(fitness)
        else:
            parent_probabilities = np.zeros(self.n_sites, dtype=float)
            parent_probabilities[eligible] = self._global_softmax_probabilities(fitness[eligible])

        # Rung 7a's replacement (same draws, same order), with the cost and the draw categories.
        parent = int(self.rng.choice(self.n_sites, p=parent_probabilities))
        death = int(self.rng.integers(0, self.n_sites))
        self.last_parent = parent
        self.parent_draws += 1
        self.young_parent_draws += int(self.age[parent] < self.young_age)

        parent_strategy = int(self.strategy[parent])
        inherited_strategy = parent_strategy
        mutated = self.rng.random() < float(self.cfg["mutation_rate"])
        if mutated:
            offset = int(self.rng.integers(1, len(STRATEGY_NAMES)))
            inherited_strategy = (inherited_strategy + offset) % len(STRATEGY_NAMES)

        replacement_changed_identity = parent != death or mutated
        self.strategy[death] = inherited_strategy
        self.lineage[death] = self.lineage[parent]

        if not replacement_changed_identity:
            if fallback:
                self.self_replacements_fallback += 1
            else:
                self.self_replacements_eligible += 1
            return

        if fallback:
            self.unfunded_births += 1
        else:
            self.funded_births += 1
            self.funded_by_strategy[parent_strategy] += 1
            self.store[parent] -= self.kappa  # before the death site is overwritten
        self.store[death] = self.newborn_store
        self.age[death] = 0
        self._reset_death_site_memory(death)


class BirthCostStoreFailedHelpAsyncModel(BirthCostMixin, StoreBoundedMemoryFailedHelpAsyncModel):
    """Test, p0 and unconditional-sharing arms."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store_birth_cost"


class BirthCostStoreShuffledFailedHelpAsyncModel(BirthCostMixin, StoreBoundedShuffledFailedHelpAsyncModel):
    """Shuffled-memory control with the same store and birth rule."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
            "_birth_cost")
