"""Rung 11b: local births, on top of rung 11a's grid models.

Pre-registration: ../README.md, section "Rung 11b" (agreed 2026-12-06).

`FamilyMixin` adds two things to rung 11a's `GridMixin`:

1. Birth placement (key `birth_placement`, fixed per class): `"random"` keeps rung 11a's rule and draw schedule
   unchanged; `"parent_cell"` gives each newborn its parent's coordinates after the starvation compaction and makes
   no newborn-position draw. The eligible parents are snapshotted with rung 10's survivor and eligibility masks
   before rung 10's births (survivors with S >= bar, in compacted index order); newborn k is appended for the k-th
   parent. With `"parent_cell"` rung 11a's `_demography` (which draws the newborns' positions) is skipped and rung
   10's is called directly, followed by the same checks.
2. Diagnostic family labels: initial individuals each found a family; a newborn inherits its parent's family unless
   its strategy mutated (a mutation always changes the strategy), in which case it founds a new family (new ids in
   append order). Families and parent uids are never read by the dynamics and consume no random draws.

Diagnostics, all measured immediately after matching and before the turns, every step unless stated:
- family-identity assortment over pair-steps and over new pairs: counts, same-family counts and Q-sums (Q = the
  probability that two distinct random living individuals share a family), pooled over the run and over the last
  10,000 steps; r = (P - Q) / (1 - Q) is computed in the runner from these sums;
- every 1,000 steps: Q, the number of families, and the same-family share over all pairs within distance 1;
- parent-offspring pair-steps;
- partner strategy assortment per focal strategy (both directions of each pair): partner classes (reciprocator,
  ALLC, ALLD), the population shares of those classes among the other individuals at that step, and own-family
  partners.
In the shuffled classes, at each redirected read (inside rung 10's `_record_source`, after its draw): whether the
source is of the current partner's family, and whether the actor's record of the source equals its record of the
current partner (both entries, and the partner's-act entry that TFT and GTFT read).
"""

from __future__ import annotations

from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    STRATEGY_IDS,
)

from ..rung3_alternating.model import NO_RECORD
from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung10_population.model import PopulationMixin
from ..rung11a_grid import model as m11a

PLACEMENTS = ("random", "parent_cell")
FAMILY_EVERY = 1_000
PARTNER_CLASSES = ("reciprocal", "ALLC", "ALLD")
_CLASS_OF = np.zeros(N_STRATEGIES, dtype=np.int64)
_CLASS_OF[STRATEGY_IDS["ALLC"]] = 1
_CLASS_OF[STRATEGY_IDS["ALLD"]] = 2  # TFT, GTFT, WSLS: 0


def family_q(family: np.ndarray) -> float | None:
    """The probability that two distinct random individuals share a family (None if N < 2)."""
    n = len(family)
    if n < 2:
        return None
    _, counts = np.unique(family, return_counts=True)
    return float(np.sum(counts * (counts - 1))) / (n * (n - 1))


def near_pairs(x: np.ndarray, y: np.ndarray, family: np.ndarray, side: int) -> tuple[int, int]:
    """(unordered pairs of distinct individuals within wrapped Chebyshev distance 1, those of the same family)."""
    by_cell: dict[int, int] = {}
    by_family_cell: dict[tuple[int, int], int] = {}
    cells = (x * side + y).tolist()
    fams = family.tolist()
    for c, f in zip(cells, fams):
        by_cell[c] = by_cell.get(c, 0) + 1
        by_family_cell[(f, c)] = by_family_cell.get((f, c), 0) + 1
    total = same = 0
    for xi, yi, f in zip(x.tolist(), y.tolist(), fams):
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                c = ((xi + ox) % side) * side + (yi + oy) % side
                total += by_cell.get(c, 0)
                same += by_family_cell.get((f, c), 0)
    n = len(fams)
    return (total - n) // 2, (same - n) // 2  # each individual counted itself once; each pair twice


class FamilyMixin:
    birth_placement: str = ""  # set by each class

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        placement = self.cfg["birth_placement"]
        if placement not in PLACEMENTS or placement != self.birth_placement:
            raise ValueError(f"birth_placement {placement!r} is not this class's {self.birth_placement!r}")
        n = self.n_sites
        self.family = np.arange(n, dtype=np.int64)
        self.next_family = n
        self.parent_uid = np.full(n, -1, dtype=np.int64)
        self.families_founded_at_birth = 0
        # Pair-step and new-pair sums (whole run and late window).
        self.fam = {k: 0 for k in ("pair_steps", "same_pair_steps", "po_pair_steps", "new_pairs", "same_new_pairs",
                                   "pair_steps_late", "same_pair_steps_late", "po_pair_steps_late",
                                   "new_pairs_late", "same_new_pairs_late")}
        self.fam_q = {k: 0.0 for k in ("pair_steps", "new_pairs", "pair_steps_late", "new_pairs_late")}
        self.family_log: list[dict[str, Any]] = []
        # Partner strategy assortment per focal strategy.
        self.partner_counts = np.zeros((N_STRATEGIES, len(PARTNER_CLASSES)), dtype=np.int64)
        self.partner_baseline = np.zeros((N_STRATEGIES, len(PARTNER_CLASSES)), dtype=float)
        self.partner_own_family = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.newborn_position_checks = 0

    # --- demography -----------------------------------------------------------------------------------------------

    def _demography(self) -> None:
        survivors = np.flatnonzero(~(self.store < self.sigma))  # rung 10's starvation set
        parents = survivors[self.store[survivors] >= self.bar]  # rung 10's eligibility, before the birth costs
        surv_uid = self.uid[survivors].copy()
        surv_family = self.family[survivors].copy()
        surv_parent_uid = self.parent_uid[survivors].copy()
        x_par, y_par = self.x[parents].copy(), self.y[parents].copy()
        par_uid = self.uid[parents].copy()
        par_family = self.family[parents].copy()
        par_strategy = self.strategy[parents].copy()
        if self.birth_placement == "random":
            super()._demography()  # rung 11a's, with its newborn-position draws
        else:
            x_surv, y_surv = self.x[survivors].copy(), self.y[survivors].copy()
            super(m11a.GridMixin, self)._demography()  # rung 10's; no newborn-position draw
            m = len(survivors)
            b = self.n_sites - m
            if b < 0 or not np.array_equal(self.uid[:m], surv_uid):
                raise RuntimeError(f"survivors are not the first {m} individuals after step {self.step_index}:"
                                   " no verdict")
            if b != len(parents):
                raise RuntimeError(f"{b} newborns for {len(parents)} eligible parents after step {self.step_index}:"
                                   " no verdict")
            self.x = np.concatenate([x_surv, x_par])
            self.y = np.concatenate([y_surv, y_par])
        if self.extinct_step is not None:
            self.family = surv_family[:0]
            self.parent_uid = surv_parent_uid[:0]
            return
        m = len(survivors)
        b = self.n_sites - m
        if b != len(parents) or not np.array_equal(self.uid[:m], surv_uid):
            raise RuntimeError(f"births do not match the eligible parents after step {self.step_index}: no verdict")
        newborn_strategy = self.strategy[m:]
        mutated = newborn_strategy != par_strategy
        new_family = par_family.copy()
        k = int(mutated.sum())
        new_family[mutated] = np.arange(self.next_family, self.next_family + k, dtype=np.int64)
        self.next_family += k
        self.families_founded_at_birth += k
        self.family = np.concatenate([surv_family, new_family])
        self.parent_uid = np.concatenate([surv_parent_uid, par_uid])
        self._check_families(m, parents, par_uid, par_family, par_strategy, x_par, y_par)

    def _check_families(self, m, parents, par_uid, par_family, par_strategy, x_par, y_par) -> None:
        n = self.n_sites
        if not (len(self.family) == len(self.parent_uid) == len(self.x) == len(self.y) == n):
            raise RuntimeError(f"family labels do not match N after step {self.step_index}: no verdict")
        index_of = self.index_of
        compacted = np.array([index_of[int(u)] for u in par_uid.tolist()], dtype=np.int64)
        if len(compacted) and not (np.array_equal(self.uid[compacted], par_uid) and np.all(compacted < m)):
            raise RuntimeError(f"a parent is not among the survivors after step {self.step_index}: no verdict")
        same_strategy = self.strategy[m:] == par_strategy
        same_family = self.family[m:] == par_family
        if not np.array_equal(same_strategy, same_family):
            raise RuntimeError(f"a newborn's family does not follow its strategy after step {self.step_index}:"
                               " no verdict")
        if not np.array_equal(self.parent_uid[m:], par_uid):
            raise RuntimeError(f"a newborn's parent is not recorded after step {self.step_index}: no verdict")
        if self.birth_placement == "parent_cell":
            if not (np.array_equal(self.x[m:], self.x[compacted]) and np.array_equal(self.y[m:], self.y[compacted])
                    and np.array_equal(self.x[m:], x_par) and np.array_equal(self.y[m:], y_par)):
                raise RuntimeError(f"a newborn is not on its parent's cell after step {self.step_index}: no verdict")
            self.newborn_position_checks += n - m

    # --- diagnostics after matching -------------------------------------------------------------------------------

    def _sample_interaction_pairs(self) -> list[tuple[int, int]]:
        kept_before = self.kept_pairs
        pairs = super()._sample_interaction_pairs()
        n_kept = self.kept_pairs - kept_before
        self._family_diagnostics(pairs, n_kept)
        return pairs

    def _family_diagnostics(self, pairs: list[tuple[int, int]], n_kept: int) -> None:
        n = self.n_sites
        late = self.step_index >= self.late_start
        family = self.family
        if len(family) != n:
            raise RuntimeError(f"family labels do not match N at step {self.step_index}: no verdict")
        q = family_q(family)
        if pairs:
            a = np.fromiter((i for i, _ in pairs), dtype=np.int64, count=len(pairs))
            b = np.fromiter((j for _, j in pairs), dtype=np.int64, count=len(pairs))
            same = family[a] == family[b]
            po = (self.parent_uid[a] == self.uid[b]) | (self.parent_uid[b] == self.uid[a])
            k = len(pairs)
            new_same = int(same[n_kept:].sum())
            k_new = k - n_kept
            add = {"pair_steps": k, "same_pair_steps": int(same.sum()), "po_pair_steps": int(po.sum()),
                   "new_pairs": k_new, "same_new_pairs": new_same}
            for key, v in add.items():
                self.fam[key] += v
                if late:
                    self.fam[key + "_late"] += v
            self.fam_q["pair_steps"] += q * k
            self.fam_q["new_pairs"] += q * k_new
            if late:
                self.fam_q["pair_steps_late"] += q * k
                self.fam_q["new_pairs_late"] += q * k_new
            # Partner strategy assortment (both directions).
            focal = np.concatenate([a, b])
            other = np.concatenate([b, a])
            s_focal = self.strategy[focal]
            c_other = _CLASS_OF[self.strategy[other]]
            np.add.at(self.partner_counts, (s_focal, c_other), 1)
            class_counts = np.bincount(_CLASS_OF[self.strategy], minlength=len(PARTNER_CLASSES)).astype(float)
            baseline = (class_counts[None, :] - np.eye(len(PARTNER_CLASSES))[_CLASS_OF[s_focal]]) / (n - 1)
            np.add.at(self.partner_baseline, s_focal, baseline)
            np.add.at(self.partner_own_family, s_focal, np.concatenate([same, same]).astype(np.int64))
        if (self.step_index + 1) % FAMILY_EVERY == 0:
            total, same_near = near_pairs(self.x, self.y, family, self.side)
            self.family_log.append({"step": int(self.step_index) + 1, "n": int(n),
                                    "q": q if q is not None else "",
                                    "families": int(len(np.unique(family))),
                                    "near_pairs": int(total), "near_pairs_same_family": int(same_near)})


class ShuffledSourceMixin:
    """Shuffled classes: what the redirected read reads, measured at each read with no extra draws."""

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        self.src = {k: 0 for k in ("reads", "same_family", "comparable", "equal_record", "equal_partner_act")}

    def _record_source(self, actor: int, partner: int) -> int:
        source = super()._record_source(actor, partner)  # rung 10's choice and counters
        if source != NO_RECORD:
            self.src["reads"] += 1
            self.src["same_family"] += int(self.family[source] == self.family[partner])
            rec = self.records[actor]
            rec_s = rec[int(self.uid[source])]
            rec_p = rec.get(int(self.uid[partner]))
            if rec_p is not None:
                self.src["comparable"] += 1
                self.src["equal_record"] += int(rec_s[0] == rec_p[0] and rec_s[1] == rec_p[1])
                self.src["equal_partner_act"] += int(rec_s[1] == rec_p[1])
        return source


class GridTest(FamilyMixin, m11a.GridTest):
    """Test arm, random births (rung 11a's model and draws, with the diagnostic layer)."""

    name = m11a.GridTest.name + "_families"
    birth_placement = "random"


class GridShuffled(ShuffledSourceMixin, FamilyMixin, m11a.GridShuffled):
    """Shuffled control, random births."""

    name = m11a.GridShuffled.name + "_families"
    birth_placement = "random"


class LocalTest(FamilyMixin, m11a.GridTest):
    """Test arm (and the ALLC-start arm), parent-cell births."""

    name = m11a.GridTest.name + "_local_births"
    birth_placement = "parent_cell"


class LocalShuffled(ShuffledSourceMixin, FamilyMixin, m11a.GridShuffled):
    """Shuffled control, parent-cell births."""

    name = m11a.GridShuffled.name + "_local_births"
    birth_placement = "parent_cell"


assert PopulationMixin in LocalTest.__mro__  # rung 10's demography is reached by skipping GridMixin

__all__ = ["FamilyMixin", "ShuffledSourceMixin", "GridTest", "GridShuffled", "LocalTest", "LocalShuffled",
           "family_q", "near_pairs", "PARTNER_CLASSES", "FAMILY_EVERY", "PLACEMENTS"]
