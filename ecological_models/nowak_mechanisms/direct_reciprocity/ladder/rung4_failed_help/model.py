"""Rung 4: failed help on top of rung 3's alternating model.

Pre-registration: ../README.md, section "Rung 4" (agreed 2026-12-01).

`FailedHelpMixin` comes first in the inheritance order. Its `_choose_action` calls `super()._choose_action` once
and applies the failure once to the returned (intended) act: an intended C fails with probability
`failed_help_probability` and becomes D. An intended D is never changed. The failure draw comes from the main
stream and is made only when the probability is above zero and the intended act is C. Rung 3's turn loop then
records and pays the executed act. The rung-3 classes are not modified.
"""

from __future__ import annotations

from typing import Any

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    DEFECT,
)

from ..rung3_alternating.model import AlternatingAsyncModel, ShuffledAlternatingAsyncModel


class FailedHelpMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.failure_probability = float(self.cfg["failed_help_probability"])
        if not 0.0 <= self.failure_probability <= 1.0:
            raise ValueError("failed_help_probability must be in [0, 1]")
        if float(self.cfg["action_error_probability"]) != 0.0:
            raise ValueError("rung 4 needs action_error_probability = 0 (failures replace C <-> D flips)")
        self.intended_gives = 0
        self.failed_gives = 0

    def _choose_action(self, actor, partner, last_action, last_payoff) -> int:
        action = super()._choose_action(actor, partner, last_action, last_payoff)
        if action != COOPERATE:
            return action
        self.intended_gives += 1
        if self.failure_probability > 0.0 and self.rng.random() < self.failure_probability:
            self.failed_gives += 1
            return DEFECT
        return action


class FailedHelpAsyncModel(FailedHelpMixin, AlternatingAsyncModel):
    """Test and p0 arms."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help"


class ShuffledFailedHelpAsyncModel(FailedHelpMixin, ShuffledAlternatingAsyncModel):
    """Shuffled-memory control: the redirect decides the intended act, then the failure applies."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_shuffled_memory"
