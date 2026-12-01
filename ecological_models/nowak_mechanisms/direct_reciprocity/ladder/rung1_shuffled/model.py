"""Rung 1 control: the rung-0 async Moran model with shuffled memory reads.

Pre-registration: ../README.md, section "Rung 1". A subclass of the unchanged
`DirectReciprocityWellMixedAsyncModel`. Only three things differ:

1. `met[i, j]` records whether i and j have played a round. It is set when a pair plays and, like memory
   updates, is visible from the next round on. It is cleared in row and column exactly when the base class
   resets memory (a replacement that changes the individual at the death site).
2. When a reciprocal actor i reads its record of partner j, the read is redirected to a partner x drawn
   uniformly from the others i has met (fresh draw per read). TFT/GTFT then read `last_action[x, i]`; WSLS reads
   `last_action[i, x]` and `last_payoff[i, x]`. If i has met no one but j, i uses the optimistic default
   (C, aspiration payoff), as the base class does for strangers.
3. Shuffle draws come from their own stream, `default_rng([seed, 1])`.

Memory updates, pairing, payoffs and replacement are the base class's.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_async_model import (
    DirectReciprocityWellMixedAsyncModel,
)
from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
    RECIPROCAL_STRATEGIES,
)

SHUFFLE_STREAM_KEY = 1
NO_RECORD = -1


class ShuffledMemoryAsyncModel(DirectReciprocityWellMixedAsyncModel):
    """Async well-mixed DR model whose reciprocal reads come from a random other met partner."""

    name = "direct_reciprocity_well_mixed_async_shuffled_memory"

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        if not bool(self.cfg["memory_enabled"]):
            raise ValueError("the shuffled control needs memory_enabled = True")
        if not bool(self.cfg["reset_memory_on_replacement"]):
            raise ValueError("the shuffled control is defined for reset_memory_on_replacement = True")
        self.shuffle_rng = np.random.default_rng([int(self.cfg["random_seed"]), SHUFFLE_STREAM_KEY])
        self.met = np.zeros((self.n_sites, self.n_sites), dtype=bool)
        self._met_snapshot = self.met
        self.default_reads = 0
        self.redirected_reads = 0

    # --- the redirect -------------------------------------------------------------------------------------

    def _record_source(self, actor: int, partner: int) -> int:
        """Whose record `actor` reads when playing `partner`: a random other met partner, or NO_RECORD."""
        others = np.flatnonzero(self._met_snapshot[actor])
        others = others[others != partner]
        if others.size == 0:
            return NO_RECORD
        return int(others[self.shuffle_rng.integers(0, others.size)])

    def _choose_action(
        self,
        actor: int,
        partner: int,
        last_action: np.ndarray,
        last_payoff: np.ndarray,
    ) -> int:
        if int(self.strategy[actor]) not in RECIPROCAL_STRATEGIES:
            return super()._choose_action(actor, partner, last_action, last_payoff)

        source = self._record_source(actor, partner)
        if source != NO_RECORD:
            self.redirected_reads += 1
            # The base rule reads last_action[source, actor] (TFT, GTFT) or
            # last_action[actor, source] and last_payoff[actor, source] (WSLS).
            return super()._choose_action(actor, source, last_action, last_payoff)

        # Optimistic default (C, aspiration payoff): every reciprocal rule cooperates, as for a stranger.
        self.default_reads += 1
        action = COOPERATE
        error_probability = float(self.cfg["action_error_probability"])
        if error_probability > 0.0 and self.rng.random() < error_probability:
            action = DEFECT
        return action

    # --- met bookkeeping ----------------------------------------------------------------------------------

    def _play_pair_games(self) -> tuple[np.ndarray, float]:
        """The base class's games line for line, plus the `met` snapshot and update per round."""
        payoff = np.zeros(self.n_sites, dtype=float)
        action_memory = self.last_action.copy()
        payoff_memory = self.last_payoff.copy()
        cooperation_count = 0
        action_count = 0
        interaction_count = np.zeros(self.n_sites, dtype=float)
        rounds_per_step = max(1, int(self.cfg["rounds_per_pair_per_step"]))

        interaction_pairs = self._sample_interaction_pairs()

        for _ in range(rounds_per_step):
            self._met_snapshot = self.met.copy()
            next_action_memory = action_memory.copy()
            next_payoff_memory = payoff_memory.copy()
            for i, j in interaction_pairs:
                action_i = self._choose_action(i, j, action_memory, payoff_memory)
                action_j = self._choose_action(j, i, action_memory, payoff_memory)
                payoff_i, payoff_j = self._pair_payoff(action_i, action_j)

                payoff[i] += payoff_i
                payoff[j] += payoff_j
                interaction_count[i] += 1.0
                interaction_count[j] += 1.0
                cooperation_count += int(action_i == COOPERATE) + int(action_j == COOPERATE)
                action_count += 2

                next_action_memory[i, j] = action_i
                next_action_memory[j, i] = action_j
                next_payoff_memory[i, j] = payoff_i
                next_payoff_memory[j, i] = payoff_j
                self.met[i, j] = True
                self.met[j, i] = True

            action_memory = next_action_memory
            payoff_memory = next_payoff_memory

        if bool(self.cfg["normalize_payoff_by_interactions"]):
            safe_count = np.where(interaction_count > 0.0, interaction_count, 1.0)
            payoff = payoff / safe_count

        self.last_action = action_memory
        self.last_payoff = payoff_memory
        cooperation_rate = cooperation_count / max(1, action_count)
        return payoff, cooperation_rate

    def _reset_death_site_memory(self, death: int) -> None:
        super()._reset_death_site_memory(death)
        self.met[death, :] = False
        self.met[:, death] = False
