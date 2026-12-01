"""Rung 3: one-way, alternating donor acts in the async well-mixed Moran model.

Pre-registration: ../README.md, section "Rung 3" (agreed 2026-12-01).

`AlternatingAsyncModel` subclasses the unchanged `DirectReciprocityWellMixedAsyncModel` and overrides only the
pair game and the WSLS rule. Pairing, parent choice, replacement and memory reset are inherited.

- Each step, a pair plays 2 x `rounds_per_pair_per_step` = 6 turns. A fair coin per pair per step (main stream)
  picks the first donor; the two then alternate. All pairs play turn 1, then turn 2, ...; acts are written after
  all donors of a turn have decided, so an act is visible from the next turn on.
- A donor gives (pays c, the recipient gets b) or not. b = temptation_payoff, c = -sucker_payoff (donation game).
- `last_action[i, j]` = i's last act as donor toward j. TFT/GTFT read `last_action[partner, actor]` (base rule).
  WSLS judges b * [partner's last act toward me] - c * [my last act toward the partner] against the aspiration
  and repeats its last act if it is at least the aspiration, otherwise switches. `last_payoff` is not read.
- Step payoff: -c per own give, +b per receipt. Cooperation rate: gives / donor acts.

`ShuffledAlternatingAsyncModel` adds rung 1's control: `met`, the redirect of every reciprocal read to a random
other met partner (fresh draw per read, stream `default_rng([seed, 1])`), and the default (C, C) otherwise.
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
    STRATEGY_IDS,
)

SHUFFLE_STREAM_KEY = 1
NO_RECORD = -1


class AlternatingAsyncModel(DirectReciprocityWellMixedAsyncModel):
    """Async well-mixed DR model with one-way donor acts taken in turn."""

    name = "direct_reciprocity_well_mixed_async_alternating"

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.benefit = float(self.cfg["temptation_payoff"])
        self.cost = -float(self.cfg["sucker_payoff"])
        if not (
            self.benefit > self.cost > 0.0
            and float(self.cfg["reward_payoff"]) == self.benefit - self.cost
            and float(self.cfg["punishment_payoff"]) == 0.0
        ):
            raise ValueError("rung 3 needs donation-game payoffs T = b, R = b - c, P = 0, S = -c")
        if bool(self.cfg["normalize_payoff_by_interactions"]):
            raise ValueError("rung 3 sums payoffs (normalize_payoff_by_interactions = False)")
        if not bool(self.cfg["memory_enabled"]):
            raise ValueError("rung 3 needs memory_enabled = True")
        self.turns_per_step = 2 * max(1, int(self.cfg["rounds_per_pair_per_step"]))

    # --- rules --------------------------------------------------------------------------------------------

    def _choose_action(
        self,
        actor: int,
        partner: int,
        last_action: np.ndarray,
        last_payoff: np.ndarray,
    ) -> int:
        if int(self.strategy[actor]) != STRATEGY_IDS["WSLS"]:
            return super()._choose_action(actor, partner, last_action, last_payoff)
        own_previous = int(last_action[actor, partner])
        partner_previous = int(last_action[partner, actor])
        cycle_value = self.benefit * partner_previous - self.cost * own_previous
        if cycle_value >= float(self.cfg["wsls_aspiration_payoff"]):
            action = own_previous
        else:
            action = DEFECT if own_previous == COOPERATE else COOPERATE
        error_probability = float(self.cfg["action_error_probability"])
        if error_probability > 0.0 and self.rng.random() < error_probability:
            action = DEFECT if action == COOPERATE else COOPERATE
        return action

    # --- the turn game ------------------------------------------------------------------------------------

    def _draw_first_donor(self, n_pairs: int) -> np.ndarray:
        """True where the pair's first member donates first this step (one fair coin per pair, main stream)."""
        return self.rng.random(n_pairs) < 0.5

    def _before_turn(self) -> None:
        pass

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        pass

    def _play_pair_games(self) -> tuple[np.ndarray, float]:
        payoff = np.zeros(self.n_sites, dtype=float)
        gives = 0
        donor_acts = 0
        pairs = self._sample_interaction_pairs()
        first_member_first = self._draw_first_donor(len(pairs))

        for turn in range(self.turns_per_step):
            self._before_turn()
            acts: list[tuple[int, int, int]] = []
            for k, (i, j) in enumerate(pairs):
                donor, recipient = (i, j) if (turn % 2 == 0) == bool(first_member_first[k]) else (j, i)
                act = self._choose_action(donor, recipient, self.last_action, self.last_payoff)
                acts.append((donor, recipient, act))
            for donor, recipient, act in acts:
                self.last_action[donor, recipient] = act
                if act == COOPERATE:
                    payoff[donor] -= self.cost
                    payoff[recipient] += self.benefit
                    gives += 1
                donor_acts += 1
            self._after_turn(acts)

        return payoff, gives / max(1, donor_acts)


class ShuffledAlternatingAsyncModel(AlternatingAsyncModel):
    """The rung-3 model with rung 1's shuffled-memory control."""

    name = "direct_reciprocity_well_mixed_async_alternating_shuffled_memory"

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        if not bool(self.cfg["reset_memory_on_replacement"]):
            raise ValueError("the shuffled control is defined for reset_memory_on_replacement = True")
        self.shuffle_rng = np.random.default_rng([int(self.cfg["random_seed"]), SHUFFLE_STREAM_KEY])
        self.met = np.zeros((self.n_sites, self.n_sites), dtype=bool)
        self._met_snapshot = self.met.copy()
        self.default_reads = 0
        self.redirected_reads = 0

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
            # TFT/GTFT read last_action[source, actor]; WSLS reads last_action[actor, source] and
            # last_action[source, actor].
            return super()._choose_action(actor, source, last_action, last_payoff)

        # Default record (C, C): every reciprocal rule gives, as toward a stranger.
        self.default_reads += 1
        action = COOPERATE
        error_probability = float(self.cfg["action_error_probability"])
        if error_probability > 0.0 and self.rng.random() < error_probability:
            action = DEFECT
        return action

    def _before_turn(self) -> None:
        self._met_snapshot = self.met.copy()

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        for donor, recipient, _ in acts:
            self.met[donor, recipient] = True
            self.met[recipient, donor] = True

    def _reset_death_site_memory(self, death: int) -> None:
        super()._reset_death_site_memory(death)
        self.met[death, :] = False
        self.met[:, death] = False
