"""Rung 6b: bounded memory on top of rung 4's failed-help models (run at rung 6a's N = 2,000).

Pre-registration: ../README.md, section "Rung 6b" (agreed 2026-12-01).

`BoundedMemoryMixin` comes first in the inheritance order. It changes only where records are kept and read:

- Records are kept by each individual separately. `own_view[i, j]` is i's own last act as donor toward j and
  `partner_view[i, j]` is j's last act as donor toward i, both as i remembers them. `remembered[i, j]` says whether
  j is in i's memory; `last_met[i, j]` is the step at which i last had j as its partner.
- At the start of each step, after pairing and before the first turn, each individual puts its current partner
  into memory if it is not there (with the default record: both acts C) and sets the last-met step. If the memory
  then holds more than `memory_capacity` partners, the one with the oldest last-met step is removed (never the
  current partner; one partner per step, so no ties). The memory rule draws no random numbers.
- Reads go through a per-actor view (`_ActorView`), so the inherited rules are unchanged: TFT/GTFT read
  `last_action[partner, actor]`, which becomes `partner_view[actor, partner]`; WSLS also reads
  `last_action[actor, partner]`, which becomes `own_view[actor, partner]`. A partner not in memory reads as the
  default (C, C).
- After each turn (rung 3's `_after_turn` hook, so an act is visible from the next turn on) an act is written to
  the donor's own view of the recipient and the recipient's view of the donor. The shared `last_action` matrix is
  still written by rung 3's turn loop but no longer read.
- A replacement that changes the individual (rung 5's rule) empties the new individual's memory and deletes every
  other individual's record of that site (`_reset_death_site_memory`, which the base calls only in that case).

Pairing is rung 0's `_sample_interaction_pairs`, copied here with the same random draws in the same order, so that
the step can tell kept pairs from pairs drawn from the freed pool (newly formed). Re-meeting counts are taken for
newly formed pairs before the step's insertions and removals.

`BoundedShuffledFailedHelpAsyncModel` is rung 4's control with the redirect pool restricted to the actor's
remembered partners other than the current one (ascending site order, rung 1's shuffle stream). Memory changes
only between steps, so no per-turn snapshot is needed.

With `memory_capacity` = N - 1 nothing is ever removed, and the classes reproduce rung 4's (and so rung 6a's) runs
exactly.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
)

from ..rung3_alternating.model import NO_RECORD
from ..rung4_failed_help.model import FailedHelpAsyncModel, ShuffledFailedHelpAsyncModel


class _ActorView:
    """What `actor` remembers, indexed like the shared `last_action` matrix. One object per model, re-aimed at
    each read (reads do not nest across actors: the control's redirect reads with the same actor)."""

    __slots__ = ("actor", "own", "partner")

    def __init__(self, own_view: np.ndarray, partner_view: np.ndarray):
        self.actor = -1
        self.own = own_view
        self.partner = partner_view

    def __getitem__(self, index: tuple[int, int]) -> int:
        row, col = index
        actor = self.actor
        if row == actor and col != actor:
            return int(self.own[actor, col])
        if col == actor and row != actor:
            return int(self.partner[actor, row])
        raise IndexError(f"actor {actor} has no record at {index}")


class BoundedMemoryMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        capacity = self.cfg["memory_capacity"]
        if type(capacity) is not int or not 2 <= capacity <= self.n_sites - 1:
            raise ValueError("memory_capacity must be an integer between 2 and n_sites - 1")
        if not bool(self.cfg["reset_memory_on_replacement"]):
            raise ValueError("rung 6b is defined for reset_memory_on_replacement = True")
        self.capacity = capacity
        n = self.n_sites
        self.own_view = np.full((n, n), COOPERATE, dtype=np.int8)
        self.partner_view = np.full((n, n), COOPERATE, dtype=np.int8)
        self.remembered = np.zeros((n, n), dtype=bool)
        self.last_met = np.full((n, n), -1, dtype=np.int64)
        self._view = _ActorView(self.own_view, self.partner_view)
        self.memory: list[list[int]] = [[] for _ in range(n)]  # remembered partners, in insertion order
        self.previous_partner = np.full(n, -1, dtype=np.int64)
        # Reported diagnostics (integer counts).
        self.new_pairs = 0
        self.remeet_both = 0
        self.remeet_one = 0
        self.remeet_neither = 0
        self.immediate_repairs = 0
        self.evictions = 0
        self.replacement_deletions = 0

    # --- pairing (rung 0's draws, plus the kept/new split) -------------------------------------------------------

    def _sample_interaction_pairs(self) -> list[tuple[int, int]]:
        p = float(self.cfg.get("partner_persistence_probability", 0.0))
        if p <= 0.0 or not self.current_pairs:
            indices = self.rng.permutation(self.n_sites)
            kept: list[tuple[int, int]] = []
            new = [(int(indices[i]), int(indices[i + 1])) for i in range(0, self.n_sites - 1, 2)]
        else:
            kept, freed = [], []
            for i, j in self.current_pairs:
                if self.rng.random() < p:
                    kept.append((i, j))
                else:
                    freed.extend([i, j])
            new = []
            if freed:
                shuffled = self.rng.permutation(freed)
                new = [(int(shuffled[k]), int(shuffled[k + 1])) for k in range(0, len(shuffled) - 1, 2)]
        self.current_pairs = kept + new
        self._update_memory(kept, new)
        return self.current_pairs

    # --- memory ---------------------------------------------------------------------------------------------------

    def _update_memory(self, kept: list[tuple[int, int]], new: list[tuple[int, int]]) -> None:
        if new:
            ni = np.fromiter((i for i, _ in new), dtype=np.int64, count=len(new))
            nj = np.fromiter((j for _, j in new), dtype=np.int64, count=len(new))
            by_i, by_j = self.remembered[ni, nj], self.remembered[nj, ni]
            both = int(np.sum(by_i & by_j))
            one = int(np.sum(by_i ^ by_j))
            self.new_pairs += len(new)
            self.remeet_both += both
            self.remeet_one += one
            self.remeet_neither += len(new) - both - one
            self.immediate_repairs += int(np.sum(self.previous_partner[ni] == nj))
        pairs = kept + new
        pi = np.fromiter((i for i, _ in pairs), dtype=np.int64, count=len(pairs))
        pj = np.fromiter((j for _, j in pairs), dtype=np.int64, count=len(pairs))
        step = self.step_index
        self.last_met[pi, pj] = step  # the current partner is now the most recent, so never the oldest
        self.last_met[pj, pi] = step
        for x, y in zip(np.concatenate((pi, pj)).tolist(), np.concatenate((pj, pi)).tolist()):
            if not self.remembered[x, y]:
                self._insert(x, y)
        self.previous_partner[pi] = pj
        self.previous_partner[pj] = pi

    def _insert(self, x: int, y: int) -> None:
        """Put y into x's memory with the default record; remove x's least recently met partner if over capacity."""
        self.remembered[x, y] = True
        self.own_view[x, y] = COOPERATE
        self.partner_view[x, y] = COOPERATE
        partners = self.memory[x]
        partners.append(y)
        if len(partners) > self.capacity:
            met = self.last_met[x]
            oldest = min(partners, key=lambda z: met[z])
            if oldest == y:
                raise RuntimeError("the current partner would be removed")
            self._forget(x, oldest)
            self.evictions += 1

    def _forget(self, x: int, y: int) -> None:
        self.memory[x].remove(y)
        self.remembered[x, y] = False
        self.own_view[x, y] = COOPERATE
        self.partner_view[x, y] = COOPERATE
        self.last_met[x, y] = -1

    def memory_sizes(self) -> np.ndarray:
        return np.fromiter((len(m) for m in self.memory), dtype=np.int64, count=self.n_sites)

    def _reset_death_site_memory(self, death: int) -> None:
        super()._reset_death_site_memory(death)
        holders = np.flatnonzero(self.remembered[:, death]).tolist()
        self.replacement_deletions += len(holders) + len(self.memory[death])
        for x in holders:
            self.memory[x].remove(death)
        self.memory[death] = []
        self.remembered[:, death] = False
        self.remembered[death, :] = False
        self.own_view[:, death] = COOPERATE
        self.own_view[death, :] = COOPERATE
        self.partner_view[:, death] = COOPERATE
        self.partner_view[death, :] = COOPERATE
        self.last_met[:, death] = -1
        self.last_met[death, :] = -1
        self.previous_partner[self.previous_partner == death] = -1
        self.previous_partner[death] = -1

    # --- reads and writes -----------------------------------------------------------------------------------------

    def _choose_action(self, actor, partner, last_action, last_payoff) -> int:
        self._view.actor = actor
        return super()._choose_action(actor, partner, self._view, last_payoff)

    def _write_views(self, acts: list[tuple[int, int, int]]) -> None:
        if not acts:
            return
        donors, recipients, executed = (np.array(column) for column in zip(*acts))
        self.own_view[donors, recipients] = executed
        self.partner_view[recipients, donors] = executed


class BoundedMemoryFailedHelpAsyncModel(BoundedMemoryMixin, FailedHelpAsyncModel):
    """Test and p0 arms."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory"

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        self._write_views(acts)
        super()._after_turn(acts)


class BoundedShuffledFailedHelpAsyncModel(BoundedMemoryMixin, ShuffledFailedHelpAsyncModel):
    """Shuffled-memory control: redirect to a random other *remembered* partner, read through the actor's view."""

    name = "direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory"

    def _record_source(self, actor: int, partner: int) -> int:
        others = sorted(z for z in self.memory[actor] if z != partner)  # ascending site order, as rung 1
        if not others:
            return NO_RECORD
        return others[int(self.shuffle_rng.integers(0, len(others)))]

    def _before_turn(self) -> None:
        pass  # memory changes only between steps; rung 1's `met` snapshot is not used

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        self._write_views(acts)  # rung 1's `met` is not updated or read
