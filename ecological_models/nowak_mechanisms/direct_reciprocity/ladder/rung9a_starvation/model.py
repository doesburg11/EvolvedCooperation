"""Rung 9a: starvation, on top of rung 8b's lumpy-food models.

Pre-registration: ../README.md, section "Rung 9a" (agreed 2026-12-03).

`StarvationMixin` comes first in the inheritance order. It replaces the step's replacement (rung 7b's
`_apply_moran_replacement`, called by rung 8a's step after the history entry) with:

1. Starvation (only if `starvation_line` sigma is not None): every individual with S < sigma at this moment (after
   the store update) dies. The set is fixed here. Each is refilled in increasing index order: eligibility S >= kappa
   + m is recomputed from the current stores, the parent is drawn with the softmax over the eligible individuals'
   delta S (current stores) with one `choice` draw from the main stream, then the mutation draw (and offset draw).
   The parent pays kappa; the newborn gets y / delta, age 0, the parent's lineage, and the site's memories and pair
   are cleared. If nobody is eligible, the parent is drawn over everyone with S >= sigma at that moment, unfunded;
   if there is nobody, the run stops (RuntimeError, no verdict).
2. The usual replacement: rung 7b's draws in rung 7b's order, with eligibility S >= kappa + m (m =
   `eligibility_margin`) and weights delta x the current stores (after the refills).

The counters inherited from rungs 7a-8b count the usual replacement only; the young-population share is sampled
at the usual parent draw (after the refills). Refills have their own counters, as
do the starvations (strategy at death, negative gift balance in the step, an executed give in the step, age).

`starvation_line` = None and `eligibility_margin` = 0 give rung 8b's model exactly. The model refuses a sigma that
is not None and not a finite number in (0, kappa), a boolean, a negative or non-finite margin, a margin other than
sigma when sigma is set, and kappa = 0.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung8b_lumpy_food.model import (
    LumpyFoodBirthCostStoreFailedHelpAsyncModel,
    LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel,
)


def _number(x: Any) -> bool:
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x)


class StarvationMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        sigma = self.cfg["starvation_line"]
        margin = self.cfg["eligibility_margin"]
        if self.kappa <= 0.0:
            raise ValueError("rung 9a needs birth_cost > 0")
        if sigma is not None and not (_number(sigma) and 0.0 < sigma < self.kappa):
            raise ValueError("starvation_line must be None or a finite number in (0, birth_cost)")
        if not (_number(margin) and margin >= 0.0):
            raise ValueError("eligibility_margin must be a finite number >= 0")
        if sigma is not None and margin != sigma:
            raise ValueError("eligibility_margin must equal starvation_line when starvation_line is set")
        self.sigma = None if sigma is None else float(sigma)
        self.margin = float(margin)
        self.bar = self.kappa + self.margin
        # Starvation counters.
        self.starved_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.starved_negative_balance = 0
        self.starved_gave = 0
        self.starved_age_sum = 0
        self.starved_young = 0
        self.starvation_steps = 0
        self.last_step_starvations = 0
        # Refill counters.
        self.refills_funded = 0
        self.refills_unfunded = 0
        self.refill_births = 0
        self.refill_mutations = 0
        self.refills_by_parent_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        # The usual replacement.
        self.usual_mutations = 0
        self.gave_this_step = np.zeros(self.n_sites, dtype=bool)

    # --- who gave this step ---------------------------------------------------------------------------------------

    def _play_pair_games(self):
        self.gave_this_step[:] = False
        return super()._play_pair_games()

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        if acts:
            donors, _, executed = (np.array(column) for column in zip(*acts))
            self.gave_this_step[donors[executed == COOPERATE]] = True
        super()._after_turn(acts)

    # --- starvation and replacement -------------------------------------------------------------------------------

    def _mutate(self, strategy: int) -> tuple[int, bool]:
        mutated = self.rng.random() < float(self.cfg["mutation_rate"])
        if mutated:
            offset = int(self.rng.integers(1, len(STRATEGY_NAMES)))
            strategy = (strategy + offset) % len(STRATEGY_NAMES)
        return strategy, mutated

    def _starve(self) -> None:
        dying = np.flatnonzero(self.store < self.sigma)  # fixed here; increasing index order
        self.last_step_starvations = int(len(dying))
        if not len(dying):
            return
        self.starvation_steps += 1
        self.starved_by_strategy += np.bincount(self.strategy[dying], minlength=N_STRATEGIES)
        self.starved_negative_balance += int(np.sum(self.latest_payoff[dying] < 0.0))
        self.starved_gave += int(np.sum(self.gave_this_step[dying]))
        self.starved_age_sum += int(self.age[dying].sum())
        self.starved_young += int(np.sum(self.age[dying] < self.young_age))
        for site in dying.tolist():
            eligible = self.store >= self.bar
            funded = bool(eligible.any())
            candidates = eligible if funded else self.store >= self.sigma
            if not candidates.any():
                raise RuntimeError("nobody with S >= starvation_line to refill a starvation death: no verdict")
            weight = self.leak * self.store
            probabilities = np.zeros(self.n_sites, dtype=float)
            probabilities[candidates] = self._global_softmax_probabilities(weight[candidates])
            parent = int(self.rng.choice(self.n_sites, p=probabilities))
            parent_strategy = int(self.strategy[parent])
            inherited, mutated = self._mutate(parent_strategy)
            self.strategy[site] = inherited
            self.lineage[site] = self.lineage[parent]
            self.refill_mutations += int(mutated)
            self.refill_births += 1  # the parent is never the starving site: always a new individual
            self.refills_by_parent_strategy[parent_strategy] += 1
            if funded:
                self.refills_funded += 1
                self.store[parent] -= self.kappa
            else:
                self.refills_unfunded += 1
            self.store[site] = self.newborn_store
            self.age[site] = 0
            self._reset_death_site_memory(site)

    def _apply_moran_replacement(self, fitness: np.ndarray) -> None:
        if self.sigma is not None:
            # Rung 8a's step has already added this step's young-population share; it is re-sampled after the
            # refills, so that it describes the population at the usual parent draw (as the young-parent count).
            young_before = float(np.mean(self.age < self.young_age))
            self._starve()
            self.young_population_sum += float(np.mean(self.age < self.young_age)) - young_before
        self._usual_replacement(self.leak * self.store)  # fresh weights from the current stores

    def _usual_replacement(self, fitness: np.ndarray) -> None:
        # Rung 7b's replacement (same draws, same order), with the bar kappa + m.
        eligible = self.store >= self.bar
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

        parent = int(self.rng.choice(self.n_sites, p=parent_probabilities))
        death = int(self.rng.integers(0, self.n_sites))
        self.last_parent = parent
        self.parent_draws += 1
        self.young_parent_draws += int(self.age[parent] < self.young_age)

        parent_strategy = int(self.strategy[parent])
        inherited_strategy, mutated = self._mutate(parent_strategy)
        self.usual_mutations += int(mutated)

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


class StarvationLumpyFoodFailedHelpAsyncModel(StarvationMixin, LumpyFoodBirthCostStoreFailedHelpAsyncModel):
    """Test, p0, unconditional-sharing and margin-only test arms."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store_birth_cost"
            "_lumpy_food_starvation")


class StarvationLumpyFoodShuffledFailedHelpAsyncModel(StarvationMixin,
                                                      LumpyFoodBirthCostStoreShuffledFailedHelpAsyncModel):
    """Shuffled-memory control and margin-only control."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
            "_birth_cost_lumpy_food_starvation")
