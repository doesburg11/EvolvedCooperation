"""Rung 11a: a grid with random movement, on top of rung 10's variable-population models.

Pre-registration: ../README.md, section "Rung 11a" (agreed 2026-12-05).

`GridMixin` replaces rung 10's pairing (persistence draw and global free pool) by the spatial encounter rules and
keeps every other rung-10 rule. Space stream `space_rng = default_rng([seed, 3])`:
- initial positions: after rung 10's initialization, all x coordinates, then all y coordinates, uniform in
  [0, grid_side);
- each step, first: one movement uniform per living individual (index order); the movers (increasing index order)
  get one direction index each, directions [(1, 0), (-1, 0), (0, 1), (0, -1)]; coordinates modulo grid_side;
- pairing: the previous pairs (all members alive after rung 10's demography) are inspected in list order and kept,
  with their orientation, if the two are within wrapped Chebyshev distance 1 (never in the rematch arm); the free
  individuals (increasing index order) get one space-stream permutation; each visited individual that is still
  unmatched lists every other free, unmatched individual within distance 1 in increasing index order and, if the
  list is not empty, picks one with one integer draw; the new pair is (visitor, chosen); pairs = kept + new;
- starvation compacts the coordinates with the other arrays; after rung 10's births, the newborns' x and then y
  coordinates are drawn in append order; parents keep their positions.
The main stream keeps the first-donor draws, failed help, GTFT's forgiveness and mutation; the food stream and the
shuffled control's stream are unchanged. Validation (a violation raises RuntimeError: no verdict) is done
immediately after matching and again after deaths and births.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_IDS,
)

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung10_population.model import PopulationShuffled, PopulationTest, _number

SPACE_STREAM_KEY = 3
DIRECTIONS = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)], dtype=np.int64)
ASSORTMENT_EVERY = 1_000
SPELL_BINS = (1, 2, 3, 4, 5, 6, 11, 21, 51, 101, 201)  # lower edges: 1, 2, 3, 4, 5, 6-10, 11-20, ..., 201+
END_REASONS = ("death", "move", "matching")
RECIPROCAL_IDS = tuple(STRATEGY_IDS[s] for s in ("TFT", "GTFT", "WSLS"))
ALLD_ID = STRATEGY_IDS["ALLD"]


def _spell_bin(length: int) -> int:
    k = 0
    for i, edge in enumerate(SPELL_BINS):
        if length >= edge:
            k = i
    return k


class GridMixin:
    rematch = False

    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        side = self.cfg["grid_side"]
        move = self.cfg["move_probability"]
        if not (isinstance(side, int) and not isinstance(side, bool) and side >= 3):
            raise ValueError("grid_side must be an integer >= 3")
        if not (_number(move) and 0.0 <= move <= 1.0):
            raise ValueError("move_probability must be in [0, 1]")
        self.side = int(side)
        self.move_probability = float(move)
        self.space_rng = np.random.default_rng([int(self.cfg["random_seed"]), SPACE_STREAM_KEY])
        n = self.n_sites
        self.x = self.space_rng.integers(0, self.side, size=n).astype(np.int64)
        self.y = self.space_rng.integers(0, self.side, size=n).astype(np.int64)
        # Retention, unpaired and act counters.
        self.eligible_pairs = 0
        self.kept_pairs = 0
        self.eligible_pairs_late = 0
        self.kept_pairs_late = 0
        self.unpaired_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.acts_total = 0
        self.gives_total = 0
        self.moves_total = 0
        # New pairs that were also a pair in the previous step (a same-dyad spell continuing through the matching).
        self.step_repairs = 0
        self.step_repairs_late = 0
        # Same-dyad contact spells, keyed by the ordered uid pair.
        self.spells: dict[tuple[int, int], int] = {}
        self.spell_hist = {r: [0] * len(SPELL_BINS) for r in END_REASONS}
        self.spell_count = {r: 0 for r in END_REASONS}
        self.spell_length_sum = {r: 0 for r in END_REASONS}
        # Cell occupancy and assortment.
        self.cell_max_sum = 0
        self.cell_max = 0
        self.assortment: list[dict[str, Any]] = []

    # --- geometry ---------------------------------------------------------------------------------------------------

    def _near(self, i: int, j: int) -> bool:
        side = self.side
        dx = abs(int(self.x[i]) - int(self.x[j]))
        dy = abs(int(self.y[i]) - int(self.y[j]))
        return min(dx, side - dx) <= 1 and min(dy, side - dy) <= 1

    def _neighbour_cells(self, cx: int, cy: int) -> list[int]:
        side = self.side
        return [((cx + ox) % side) * side + (cy + oy) % side for ox in (-1, 0, 1) for oy in (-1, 0, 1)]

    def _move(self) -> None:
        n = self.n_sites
        u = self.space_rng.random(n)
        movers = np.flatnonzero(u < self.move_probability)
        if len(movers):
            d = DIRECTIONS[self.space_rng.integers(0, 4, size=len(movers))]
            self.x[movers] = (self.x[movers] + d[:, 0]) % self.side
            self.y[movers] = (self.y[movers] + d[:, 1]) % self.side
        self.moves_total += len(movers)

    # --- assortment ------------------------------------------------------------------------------------------------

    def _measure_assortment(self) -> None:
        side, n = self.side, self.n_sites
        cell = self.x * side + self.y
        recip = np.isin(self.strategy, RECIPROCAL_IDS)
        total = np.bincount(cell, minlength=side * side).reshape(side, side)
        rec = np.bincount(cell, weights=recip.astype(float), minlength=side * side).reshape(side, side)
        nb_total = sum(np.roll(np.roll(total, ox, 0), oy, 1) for ox in (-1, 0, 1) for oy in (-1, 0, 1))
        nb_rec = sum(np.roll(np.roll(rec, ox, 0), oy, 1) for ox in (-1, 0, 1) for oy in (-1, 0, 1))
        others = nb_total[self.x, self.y] - 1
        others_rec = nb_rec[self.x, self.y] - recip
        r_total = int(recip.sum())
        entry: dict[str, Any] = {"step": int(self.step_index) + 1, "n": int(n), "reciprocal_share": r_total / n}
        for label, mask in (("reciprocal", recip), ("ALLD", self.strategy == ALLD_ID)):
            focal = np.flatnonzero(mask)
            isolated = int(np.sum(others[focal] == 0))
            ok = focal[others[focal] > 0]
            entry[f"{label}_focals"] = int(len(focal))
            entry[f"{label}_isolated"] = isolated
            entry[f"{label}_neighbour_reciprocal_share"] = (float(np.mean(others_rec[ok] / others[ok]))
                                                            if len(ok) else "")
            entry[f"{label}_population_reciprocal_share"] = (
                float(np.mean((r_total - recip[ok]) / (n - 1))) if len(ok) and n > 1 else "")
        self.assortment.append(entry)

    # --- pairing ---------------------------------------------------------------------------------------------------

    def _sample_interaction_pairs(self) -> list[tuple[int, int]]:
        n = self.n_sites
        self._move()
        if (self.step_index + 1) % ASSORTMENT_EVERY == 0:  # steps 1,000, 2,000, ..., 50,000
            self._measure_assortment()
        late = self.step_index >= self.late_start
        previous = list(self.current_pairs)  # all members alive (rung 10's demography removed the rest)
        kept: list[tuple[int, int]] = []
        if not self.rematch:
            kept = [(i, j) for i, j in previous if self._near(i, j)]
        self.eligible_pairs += len(previous)
        self.kept_pairs += len(kept)
        if late:
            self.eligible_pairs_late += len(previous)
            self.kept_pairs_late += len(kept)
        partner = np.full(n, -1, dtype=np.int64)
        for i, j in kept:
            partner[i], partner[j] = j, i
        free = np.flatnonzero(partner < 0)
        side = self.side
        cells: dict[int, list[int]] = {}
        for i in free.tolist():
            cells.setdefault(int(self.x[i]) * side + int(self.y[i]), []).append(i)
        new: list[tuple[int, int]] = []
        if len(free):
            for i in self.space_rng.permutation(free).tolist():
                if partner[i] >= 0:
                    continue
                cand = sorted(j for c in self._neighbour_cells(int(self.x[i]), int(self.y[i]))
                              for j in cells.get(c, ()) if j != i and partner[j] < 0)
                if not cand:
                    continue
                j = cand[int(self.space_rng.integers(0, len(cand)))]
                partner[i], partner[j] = j, i
                new.append((i, j))
        self._check_pairing(previous, kept, new, partner)
        uid = self.uid
        prev_keys = {tuple(sorted((int(uid[i]), int(uid[j])))) for i, j in previous}
        repairs = sum(1 for i, j in new if tuple(sorted((int(uid[i]), int(uid[j])))) in prev_keys)
        self.step_repairs += repairs
        if late:
            self.step_repairs_late += repairs
        self._update_spells(previous, kept + new)
        self.current_pairs = kept + new
        self._update_memory(kept, new)
        paired = 2 * len(self.current_pairs)
        unpaired = partner < 0
        self.unpaired_steps += n - paired
        self.unpaired_by_strategy += np.bincount(self.strategy[unpaired], minlength=N_STRATEGIES)
        self.last_step_paired = paired
        occupancy = float(self.memory_sizes().mean()) if n else 0.0
        self.memory_occupancy_sum += occupancy
        if late:
            self.memory_occupancy_sum_late += occupancy
        cmax = int(np.bincount(self.x * side + self.y, minlength=side * side).max())
        self.cell_max_sum += cmax
        self.cell_max = max(self.cell_max, cmax)
        return self.current_pairs

    def _check_pairing(self, previous, kept, new, partner) -> None:
        n, side = self.n_sites, self.side
        if not (len(self.x) == len(self.y) == n and self.x.dtype.kind == "i" and self.y.dtype.kind == "i"
                and (n == 0 or (0 <= int(self.x.min()) and int(self.x.max()) < side
                                and 0 <= int(self.y.min()) and int(self.y.max()) < side))):
            raise RuntimeError(f"a position outside the grid at step {self.step_index}: no verdict")
        seen = np.zeros(n, dtype=bool)
        for i, j in kept + new:
            if i == j or seen[i] or seen[j] or not self._near(i, j):
                raise RuntimeError(f"invalid pair ({i}, {j}) at step {self.step_index}: no verdict")
            seen[i] = seen[j] = True
        expected = [] if self.rematch else [(i, j) for i, j in previous if self._near(i, j)]
        if kept != expected:
            raise RuntimeError(f"kept pairs are not the surviving near pairs at step {self.step_index}: no verdict")
        expected_partner = np.full(n, -1, dtype=np.int64)
        for i, j in kept + new:
            expected_partner[i], expected_partner[j] = j, i
        if len(partner) != n or not np.array_equal(np.asarray(partner), expected_partner):
            raise RuntimeError(f"the partner array does not match the pairs at step {self.step_index}: no verdict")
        lonely = np.flatnonzero(~seen)
        cells: dict[int, list[int]] = {}
        for i in lonely.tolist():
            cells.setdefault(int(self.x[i]) * side + int(self.y[i]), []).append(i)
        for i in lonely.tolist():
            for c in self._neighbour_cells(int(self.x[i]), int(self.y[i])):
                if any(j != i for j in cells.get(c, ())):
                    raise RuntimeError(f"two unpaired individuals within distance 1 at step {self.step_index}:"
                                       " the matching is not maximal: no verdict")

    def _end_spell(self, key: tuple[int, int], reason: str) -> None:
        length = self.spells.pop(key)
        self.spell_count[reason] += 1
        self.spell_length_sum[reason] += length
        self.spell_hist[reason][_spell_bin(length)] += 1

    def _update_spells(self, previous, pairs) -> None:
        uid = self.uid
        now = {}
        for i, j in pairs:
            a, b = int(uid[i]), int(uid[j])
            now[(a, b) if a < b else (b, a)] = (i, j)
        alive = self.index_of
        for key in list(self.spells):
            if key in now:
                continue
            a, b = key
            if a not in alive or b not in alive:
                self._end_spell(key, "death")
            elif not self._near(alive[a], alive[b]):
                self._end_spell(key, "move")
            else:
                self._end_spell(key, "matching")  # only possible in the rematch arm
        for key in now:
            self.spells[key] = self.spells.get(key, 0) + 1

    def _after_turn(self, acts) -> None:
        self.acts_total += len(acts)
        self.gives_total += sum(1 for _, _, a in acts if a == COOPERATE)
        super()._after_turn(acts)

    # --- demography ------------------------------------------------------------------------------------------------

    def _demography(self) -> None:
        survivors = np.flatnonzero(~(self.store < self.sigma))  # rung 10's starvation set
        x_surv, y_surv = self.x[survivors].copy(), self.y[survivors].copy()
        uid_surv = self.uid[survivors].copy()
        super()._demography()
        m = len(survivors)
        b = self.n_sites - m
        if b < 0 or not np.array_equal(self.uid[:m], uid_surv):
            raise RuntimeError(f"survivors are not the first {m} individuals after step {self.step_index}: no verdict")
        nx = self.space_rng.integers(0, self.side, size=b).astype(np.int64)
        ny = self.space_rng.integers(0, self.side, size=b).astype(np.int64)
        self.x = np.concatenate([x_surv, nx])
        self.y = np.concatenate([y_surv, ny])
        if len(self.x) != self.n_sites or len(self.y) != self.n_sites:
            raise RuntimeError(f"positions do not match N after step {self.step_index}: no verdict")
        if self.n_sites and not (0 <= int(self.x.min()) and int(self.x.max()) < self.side
                                 and 0 <= int(self.y.min()) and int(self.y.max()) < self.side):
            raise RuntimeError(f"a position outside the grid after step {self.step_index}: no verdict")

    def finish_spells(self) -> dict[str, Any]:
        """Close the spells ended by a death in the final step; the rest are still running (censored)."""
        for key in list(self.spells):
            if key[0] not in self.index_of or key[1] not in self.index_of:
                self._end_spell(key, "death")
        lengths = list(self.spells.values())
        return {"count": len(lengths), "mean": (sum(lengths) / len(lengths)) if lengths else ""}


class GridTest(GridMixin, PopulationTest):
    """Test and unconditional-sharing arms."""

    name = PopulationTest.name + "_grid"


class GridRematch(GridMixin, PopulationTest):
    """No pair is kept: every step everyone is matched afresh (reported arm)."""

    name = PopulationTest.name + "_grid_rematch"
    rematch = True


class GridShuffled(GridMixin, PopulationShuffled):
    """Shuffled-memory control."""

    name = PopulationShuffled.name + "_grid"


def torus_distance(side: int, ax: int, ay: int, bx: int, by: int) -> int:
    dx = abs(ax - bx)
    dy = abs(ay - by)
    return max(min(dx, side - dx), min(dy, side - dy))


__all__ = ["GridMixin", "GridTest", "GridRematch", "GridShuffled", "torus_distance"]
