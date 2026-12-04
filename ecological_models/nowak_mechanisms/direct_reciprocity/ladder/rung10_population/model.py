"""Rung 10: population size follows food, on top of rung 9a's starvation models.

Pre-registration: ../README.md, section "Rung 10" (agreed 2026-12-04).

Two layers.

`SparseMemoryMixin` keeps rung 6b's bounded memory with the same rules, but per individual instead of in N x N
matrices, so that individuals can be removed and added cheaply. Each individual has a unique id (`uid`); its
records are a dict {partner uid: [own last act toward the partner, the partner's last act toward it, last-met
step]} in insertion order (rung 6b's memory list order), and `holders[uid]` is the set of individuals that hold a
record of it. Reads, writes, insertion, eviction (the least recently met, first in insertion order on ties),
re-meeting counters and the deletion of a replaced individual's records are rung 6b's. The shared `last_action`
and `last_payoff` matrices were written but never read from rung 6b on; they are replaced by a write-only sink.
On rung 9a's classes (fixed N) this layer reproduces rung 9a exactly (tests).

`PopulationMixin` (rung 10) changes the population rules. The step:
1. pairing (below) and rung 3's six turns, unchanged;
2. food: K = F / L catches over the N living individuals (rung 8b's draw with N = the current population);
3. store update S <- ((1 - delta) S + food - u) + pi, u = `upkeep`;
4. the history entry (before deaths and births; it also records `n_before`);
5. starvation: every individual with S < sigma dies (the set fixed here); its records are deleted from every memory,
   its own records are deleted, its pair is broken; survivors keep their order;
6. births: every survivor with S >= kappa + m (rung 9a's bar R), in increasing index order, gives birth once: it
   pays kappa, then one mutation draw (and an offset draw if it mutates) from the main stream; the newborn is
   appended with store kappa, age 0, the parent's lineage, the (possibly mutated) strategy, no records, no partner;
7. guards on N after the step (1 <= N <= 8,000), the stores (>= sigma, total <= 200,000) and the energy balance;
   a violation raises RuntimeError (no verdict). N = 0 is recorded as an extinction (the runner ends the run).
Pairing: with w > 0, each previous pair (both alive) is kept with one main-stream draw (pair order); the free pool
is the members of the pairs not kept (pair order), then every other individual without a partner (index order); if
the pool is not empty, one permutation, paired in order, the last one of an odd pool unpaired. Pairs are the kept
ones followed by the new ones. With w = 0: one permutation of everyone (rung 6b's branch).

The Moran replacement (softmax parent draw and random death) and rung 9a's refills are not used; their counters stay
0. `selection_temperature` is not read.
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model import (
    COOPERATE,
    STRATEGY_NAMES,
)

from ..rung3_alternating.model import NO_RECORD
from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung8b_lumpy_food.model import HISTORY_EVERY
from ..rung9a_starvation.model import (
    StarvationLumpyFoodFailedHelpAsyncModel,
    StarvationLumpyFoodShuffledFailedHelpAsyncModel,
)

N_MAX = 8_000
ENERGY_MAX = 200_000.0
ENERGY_TOL = 1e-9
LATE_WINDOW = 10_000
POOLED_COOP_WINDOW = 1_000
LIFETIME_BIRTHS_BINS = 21  # 0, 1, ..., 19, and 20 or more
AGE_BIN_WIDTH = 50
AGE_BINS = 41  # [0, 50), [50, 100), ..., [1,950, 2,000), and 2,000 or more


class _Sink:
    """Write-only stand-in for the shared `last_action` / `last_payoff` matrices (never read from rung 6b on)."""

    def __setitem__(self, index, value) -> None:
        pass

    def __getitem__(self, index):
        raise RuntimeError("the shared action/payoff matrices are not read from rung 6b on")


_SINK = _Sink()


class _SparseView:
    """What `actor` remembers, indexed like the shared `last_action` matrix (rung 6b's `_ActorView`)."""

    __slots__ = ("actor", "model")

    def __init__(self, model):
        self.actor = -1
        self.model = model

    def __getitem__(self, index: tuple[int, int]) -> int:
        row, col = index
        actor = self.actor
        m = self.model
        if row == actor and col != actor:
            rec = m.records[actor].get(int(m.uid[col]))
            return COOPERATE if rec is None else int(rec[0])
        if col == actor and row != actor:
            rec = m.records[actor].get(int(m.uid[row]))
            return COOPERATE if rec is None else int(rec[1])
        raise IndexError(f"actor {actor} has no record at {index}")


class SparseMemoryMixin:
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        n = self.n_sites
        # Rung 6b's matrices and the shared matrices are replaced.
        self.own_view = self.partner_view = self.remembered = self.last_met = None
        self.memory = None
        self.previous_partner = None
        self.last_action = _SINK
        self.last_payoff = _SINK
        if hasattr(self, "met"):
            self.met = None
            self._met_snapshot = None
        self.uid = np.arange(n, dtype=np.int64)
        self.next_uid = n
        self.index_of: dict[int, int] = {i: i for i in range(n)}
        self.records: list[dict[int, list[int]]] = [{} for _ in range(n)]
        self.holders: dict[int, set[int]] = {i: set() for i in range(n)}
        self.previous_partner_uid = np.full(n, -1, dtype=np.int64)
        self._view = _SparseView(self)

    # --- memory (rung 6b's rules) ---------------------------------------------------------------------------------

    def _update_memory(self, kept: list[tuple[int, int]], new: list[tuple[int, int]]) -> None:
        uid, records = self.uid, self.records
        if new:
            both = one = 0
            for i, j in new:
                by_i = int(uid[j]) in records[i]
                by_j = int(uid[i]) in records[j]
                both += by_i and by_j
                one += by_i != by_j
                self.immediate_repairs += int(self.previous_partner_uid[i] == uid[j])
            self.new_pairs += len(new)
            self.remeet_both += both
            self.remeet_one += one
            self.remeet_neither += len(new) - both - one
        step = self.step_index
        pairs = kept + new
        firsts = [i for i, _ in pairs] + [j for _, j in pairs]
        seconds = [j for _, j in pairs] + [i for i, _ in pairs]
        for x, y in zip(firsts, seconds):
            uy = int(uid[y])
            rec = records[x].get(uy)
            if rec is None:
                self._insert(x, y)
            else:
                rec[2] = step
            self.previous_partner_uid[x] = uy

    def _insert(self, x: int, y: int) -> None:
        ux, uy = int(self.uid[x]), int(self.uid[y])
        rec = self.records[x]
        rec[uy] = [COOPERATE, COOPERATE, self.step_index]
        self.holders[uy].add(ux)
        if len(rec) > self.capacity:
            oldest = min(rec, key=lambda z: rec[z][2])  # first minimal in insertion order, as rung 6b's list
            if oldest == uy:
                raise RuntimeError("the current partner would be removed")
            self._forget(x, oldest)
            self.evictions += 1

    def _forget(self, x: int, uy: int) -> None:
        del self.records[x][uy]
        self.holders[uy].discard(int(self.uid[x]))

    def memory_sizes(self) -> np.ndarray:
        return np.fromiter((len(r) for r in self.records), dtype=np.int64, count=len(self.records))

    def _delete_records_of(self, site: int) -> int:
        """Delete every record of the individual at `site` and its own records; return the number deleted."""
        u = int(self.uid[site])
        holders = self.holders.pop(u, set())
        for h in holders:
            del self.records[self.index_of[h]][u]
        own = self.records[site]
        for p in own:
            hp = self.holders.get(p)
            if hp is not None:
                hp.discard(u)
        deleted = len(holders) + len(own)
        self.records[site] = {}
        return deleted

    def _reset_death_site_memory(self, death: int) -> None:
        # Fixed-N replacement (rung 9a's classes): rung 6b's deletion, then a new identity at the site.
        old = int(self.uid[death])
        self.replacement_deletions += self._delete_records_of(death)
        self.previous_partner_uid[self.previous_partner_uid == old] = -1
        self.previous_partner_uid[death] = -1
        new = self.next_uid
        self.next_uid += 1
        self.uid[death] = new
        del self.index_of[old]
        self.index_of[new] = death
        self.holders[new] = set()

    def _write_views(self, acts: list[tuple[int, int, int]]) -> None:
        uid, records = self.uid, self.records
        for donor, recipient, executed in acts:
            records[donor][int(uid[recipient])][0] = int(executed)
            records[recipient][int(uid[donor])][1] = int(executed)

    def _redirect_candidates(self, actor: int, partner: int) -> list[int]:
        index_of = self.index_of
        return sorted(index_of[u] for u in self.records[actor] if index_of[u] != partner)


class SparseStarvationTest(SparseMemoryMixin, StarvationLumpyFoodFailedHelpAsyncModel):
    """Rung 9a's test class with the sparse memory (equivalence tests only)."""


class SparseStarvationShuffled(SparseMemoryMixin, StarvationLumpyFoodShuffledFailedHelpAsyncModel):
    """Rung 9a's control class with the sparse memory (equivalence tests only)."""

    def _record_source(self, actor: int, partner: int) -> int:
        others = self._redirect_candidates(actor, partner)
        if not others:
            return NO_RECORD
        return others[int(self.shuffle_rng.integers(0, len(others)))]


def _number(x: Any) -> bool:
    return not isinstance(x, bool) and isinstance(x, (int, float)) and math.isfinite(x)


class PopulationMixin(SparseMemoryMixin):
    def __init__(self, cfg: dict[str, Any]):
        super().__init__(cfg)
        upkeep = self.cfg["upkeep"]
        if not (_number(upkeep) and upkeep >= 0.0):
            raise ValueError("upkeep must be a finite number >= 0")
        if self.sigma is None:
            raise ValueError("rung 10 needs a starvation line")
        self.upkeep = float(upkeep)
        self.steps_total = int(self.cfg["simulation_steps"])
        self.late_start = self.steps_total - LATE_WINDOW
        self.pooled_start = self.steps_total - POOLED_COOP_WINDOW
        n = self.n_sites
        self.births_count = np.zeros(n, dtype=np.int64)  # lifetime births of each living individual
        self.extinct_step: int | None = None
        # Population counters.
        self.n_after: list[int] = []
        self.deaths_total = 0
        self.births_total = 0
        self.births_by_parent_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.newborns_by_strategy = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.birth_mutations = 0
        self.above_bar = np.zeros(N_STRATEGIES, dtype=np.int64)  # at the birth step (survivors)
        self.present_at_birth_step = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.death_age_sum = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.death_lifetime_births_sum = np.zeros(N_STRATEGIES, dtype=np.int64)
        self.death_lifetime_births_hist = np.zeros((N_STRATEGIES, LIFETIME_BIRTHS_BINS), dtype=np.int64)
        self.death_age_hist = np.zeros((N_STRATEGIES, AGE_BINS), dtype=np.int64)
        self.mutation_out = np.zeros(N_STRATEGIES, dtype=np.int64)  # parent strategy of mutated births
        self.mutation_in = np.zeros(N_STRATEGIES, dtype=np.int64)   # newborn strategy of mutated births
        self.late_steps = 0
        self.pooled_steps = 0
        self.remeet_late = {"new_pairs": 0, "remeet_both": 0, "remeet_one": 0, "remeet_neither": 0,
                            "immediate_repairs": 0}
        self.death_deletions = 0
        self.pairs_broken_by_death = 0
        self.pairs_broken_by_death_late = 0
        self.unpaired_steps = 0
        self.memory_occupancy_sum = 0.0
        self.memory_occupancy_sum_late = 0.0
        self.step_acts = 0
        self.step_gives = 0
        self.pooled_acts = 0
        self.pooled_gives = 0
        self.last_step_acts = 0
        self.last_step_paired = 0
        self.redirect_candidates_sum = 0
        self.redirect_reads = 0
        self.redirect_candidates_sum_late = 0
        self.default_reads_late = 0
        self.redirected_reads_late = 0
        self.energy_residual_max = 0.0
        self.final_post_shares: list[float] | None = None

    # --- pairing --------------------------------------------------------------------------------------------------

    def _update_memory(self, kept, new) -> None:
        before = {k: getattr(self, k) for k in self.remeet_late}
        super()._update_memory(kept, new)
        if self.step_index >= self.late_start:
            for k in self.remeet_late:
                self.remeet_late[k] += getattr(self, k) - before[k]

    def _sample_interaction_pairs(self) -> list[tuple[int, int]]:
        p = float(self.cfg["partner_persistence_probability"])
        n = self.n_sites
        if p <= 0.0:
            kept: list[tuple[int, int]] = []
            indices = self.rng.permutation(n)
            new = [(int(indices[i]), int(indices[i + 1])) for i in range(0, n - 1, 2)]
        else:
            kept, freed = [], []
            for i, j in self.current_pairs:
                if self.rng.random() < p:
                    kept.append((i, j))
                else:
                    freed.extend([i, j])
            in_pair = np.zeros(n, dtype=bool)
            for i, j in self.current_pairs:
                in_pair[i] = in_pair[j] = True
            pool = freed + np.flatnonzero(~in_pair).tolist()
            new = []
            if pool:
                shuffled = self.rng.permutation(np.asarray(pool, dtype=np.int64))
                new = [(int(shuffled[k]), int(shuffled[k + 1])) for k in range(0, len(shuffled) - 1, 2)]
        self.current_pairs = kept + new
        self._update_memory(kept, new)
        paired = 2 * len(self.current_pairs)
        self.unpaired_steps += n - paired
        self.last_step_paired = paired
        occupancy = float(self.memory_sizes().mean()) if n else 0.0
        self.memory_occupancy_sum += occupancy
        if self.step_index >= self.late_start:
            self.memory_occupancy_sum_late += occupancy
        return self.current_pairs

    # --- turns ----------------------------------------------------------------------------------------------------

    def _play_pair_games(self):
        self.step_acts = 0
        self.step_gives = 0
        return super()._play_pair_games()

    def _after_turn(self, acts: list[tuple[int, int, int]]) -> None:
        self.step_acts += len(acts)
        self.step_gives += sum(1 for _, _, a in acts if a == COOPERATE)
        super()._after_turn(acts)

    # --- the step -------------------------------------------------------------------------------------------------

    def step(self) -> dict[str, float]:
        if self.extinct_step is not None:
            raise RuntimeError("the population is extinct")
        n = self.n_sites
        total_before = float(self.store.sum())
        payoff, cooperation_rate = self._play_pair_games()
        food = self._draw_food()
        if float(np.sum(food)) != float(self.food_per_step):
            raise RuntimeError(f"food is not {self.food_per_step} units at step {self.step_index}: no verdict")
        self.latest_food = np.broadcast_to(food, (n,)).copy()
        self.store = ((1.0 - self.leak) * self.store + food - self.upkeep) + payoff
        expected = (1.0 - self.leak) * total_before + float(np.sum(food)) - self.upkeep * n + float(payoff.sum())
        self._check_energy(float(self.store.sum()), expected, "store update")
        self.age += 1
        weight = self.leak * self.store
        self.latest_payoff = payoff.copy()
        self.latest_fitness = weight.copy()
        metrics = self._metrics(payoff, weight, cooperation_rate)
        metrics["n_before"] = float(n)
        shares = [metrics[f"{name}_frequency"] for name in STRATEGY_NAMES]
        if not (all(0.0 <= x <= 1.0 for x in shares) and math.isclose(sum(shares), 1.0, abs_tol=1e-9)
                and len(self.strategy) == n and 0.0 <= metrics["mean_cooperation_rate"] <= 1.0):
            raise RuntimeError(f"invalid history entry at step {self.step_index}: no verdict")
        self.history.append(metrics)
        self.pre_replacement_strategy = self.strategy.copy()
        self.young_population_sum += float(np.mean(self.age < self.young_age))
        self.last_step_acts = self.step_acts
        if self.step_index >= self.pooled_start:
            self.pooled_steps += 1
            self.pooled_acts += self.step_acts
            self.pooled_gives += self.step_gives
        if self.step_index >= self.late_start:
            self.late_steps += 1
        self._demography()
        self.step_index += 1
        if self.step_index % HISTORY_EVERY == 0 and self.extinct_step is None:
            shares = np.bincount(self.strategy, minlength=N_STRATEGIES) / self.n_sites
            self.share_history.append((int(self.step_index), [float(x) for x in shares], int(self.n_sites)))
        if self.step_index == self.steps_total and self.extinct_step is None:
            self.final_post_shares = [float(x) for x in np.bincount(self.strategy, minlength=N_STRATEGIES)
                                      / self.n_sites]
        return metrics

    def _check_energy(self, actual: float, expected: float, where: str) -> None:
        residual = abs(actual - expected) / max(1.0, abs(expected))
        if not (math.isfinite(actual) and math.isfinite(expected) and residual <= ENERGY_TOL):
            raise RuntimeError(f"energy balance off ({where}) by {residual!r} at step {self.step_index}: no verdict")
        self.energy_residual_max = max(self.energy_residual_max, residual)

    def _check_identity(self) -> None:
        """Arrays, pairs, records and holders after the step's deaths and births."""
        n = self.n_sites
        for name in ("strategy", "lineage", "store", "age", "uid", "previous_partner_uid", "births_count",
                     "gave_this_step"):
            if len(getattr(self, name)) != n:
                raise RuntimeError(f"{name} has {len(getattr(self, name))} entries for N = {n}: no verdict")
        if len(self.records) != n or len(self.index_of) != n or len(self.holders) != n:
            raise RuntimeError(f"records, index or holders do not match N = {n}: no verdict")
        seen = np.zeros(n, dtype=bool)
        for i, j in self.current_pairs:
            if not (0 <= i < n and 0 <= j < n) or i == j or seen[i] or seen[j]:
                raise RuntimeError(f"invalid pair ({i}, {j}) after step {self.step_index}: no verdict")
            seen[i] = seen[j] = True
        uid, index_of, holders = self.uid, self.index_of, self.holders
        held = 0
        for i, rec in enumerate(self.records):
            if len(rec) > self.capacity:
                raise RuntimeError(f"a memory above capacity after step {self.step_index}: no verdict")
            owner = int(uid[i])
            if index_of.get(owner) != i:
                raise RuntimeError(f"index of {owner} is not {i} after step {self.step_index}: no verdict")
            for u in rec:
                hs = holders.get(u)
                if u not in index_of or hs is None or owner not in hs:
                    raise RuntimeError(f"a record of an absent individual after step {self.step_index}: no verdict")
            held += len(rec)
        if holders.keys() != index_of.keys():
            raise RuntimeError(f"holder entries do not match the living individuals after step {self.step_index}")
        if sum(len(hs) for hs in holders.values()) != held:
            raise RuntimeError(f"holders do not match the records after step {self.step_index}: no verdict")

    def _demography(self) -> None:
        n = self.n_sites
        energy_before = float(self.store.sum())
        counts_before = np.bincount(self.strategy, minlength=N_STRATEGIES)
        dead_mask = self.store < self.sigma
        dead = np.flatnonzero(dead_mask)
        late = self.step_index >= self.late_start

        # Starvation (rung 9a's counters, no refills).
        self.last_step_starvations = int(len(dead))
        dead_strategy = self.strategy[dead]
        if len(dead):
            self.starvation_steps += 1
            self.starved_by_strategy += np.bincount(dead_strategy, minlength=N_STRATEGIES)
            self.starved_negative_balance += int(np.sum(self.latest_payoff[dead] < 0.0))
            self.starved_gave += int(np.sum(self.gave_this_step[dead]))
            self.starved_age_sum += int(self.age[dead].sum())
            self.starved_young += int(np.sum(self.age[dead] < self.young_age))
            self.death_age_sum += np.bincount(dead_strategy, weights=self.age[dead],
                                              minlength=N_STRATEGIES).astype(np.int64)
            lifetime = self.births_count[dead]
            self.death_lifetime_births_sum += np.bincount(dead_strategy, weights=lifetime,
                                                          minlength=N_STRATEGIES).astype(np.int64)
            np.add.at(self.death_lifetime_births_hist,
                      (dead_strategy, np.minimum(lifetime, LIFETIME_BIRTHS_BINS - 1)), 1)
            np.add.at(self.death_age_hist, (dead_strategy, np.minimum(self.age[dead] // AGE_BIN_WIDTH,
                                                                      AGE_BINS - 1)), 1)
            self.deaths_total += len(dead)
            for site in dead.tolist():
                self.death_deletions += self._delete_records_of(site)
            # Pairs with a dead member are broken; the rest are re-indexed below.
            broken = sum(1 for i, j in self.current_pairs if dead_mask[i] or dead_mask[j])
            self.pairs_broken_by_death += broken
            if late:
                self.pairs_broken_by_death_late += broken

        # Compaction: survivors keep their order.
        removed = float(self.store[dead].sum())
        survivors = np.flatnonzero(~dead_mask)
        if len(dead):
            new_index = np.full(n, -1, dtype=np.int64)
            new_index[survivors] = np.arange(len(survivors))
            self.current_pairs = [(int(new_index[i]), int(new_index[j])) for i, j in self.current_pairs
                                  if not (dead_mask[i] or dead_mask[j])]
            dead_uids = set(self.uid[dead].tolist())
            for name in ("strategy", "lineage", "store", "age", "uid", "previous_partner_uid", "births_count",
                         "gave_this_step"):
                setattr(self, name, getattr(self, name)[survivors])
            self.records = [self.records[k] for k in survivors.tolist()]
            # A survivor whose previous partner died no longer has one to re-pair with.
            stale = np.isin(self.previous_partner_uid, np.fromiter(dead_uids, dtype=np.int64))
            self.previous_partner_uid[stale] = -1
        m = len(survivors)
        self._check_energy(float(self.store.sum()), energy_before - removed, "deaths")
        energy_survivors = float(self.store.sum())

        # Births, in increasing index order of the survivors.
        present = np.bincount(self.strategy, minlength=N_STRATEGIES)
        parents = np.flatnonzero(self.store >= self.bar)
        self.present_at_birth_step += present
        self.above_bar += np.bincount(self.strategy[parents], minlength=N_STRATEGIES)
        new_strategy = []
        mutated_from: list[int] = []
        mutated_to: list[int] = []
        for k in parents.tolist():
            self.store[k] -= self.kappa
            parent_strategy = int(self.strategy[k])
            inherited, mutated = self._mutate(parent_strategy)
            new_strategy.append(inherited)
            self.births_by_parent_strategy[parent_strategy] += 1
            self.newborns_by_strategy[inherited] += 1
            self.birth_mutations += int(mutated)
            if mutated:
                self.mutation_out[parent_strategy] += 1
                self.mutation_in[inherited] += 1
                mutated_from.append(parent_strategy)
                mutated_to.append(inherited)
            self.births_count[k] += 1
        b = len(parents)
        if b:
            new_uids = np.arange(self.next_uid, self.next_uid + b, dtype=np.int64)
            self.next_uid += b
            self.strategy = np.concatenate([self.strategy, np.asarray(new_strategy, dtype=self.strategy.dtype)])
            self.lineage = np.concatenate([self.lineage, self.lineage[parents]])
            self.store = np.concatenate([self.store, np.full(b, self.newborn_store)])
            self.age = np.concatenate([self.age, np.zeros(b, dtype=self.age.dtype)])
            self.uid = np.concatenate([self.uid, new_uids])
            self.previous_partner_uid = np.concatenate([self.previous_partner_uid, np.full(b, -1, dtype=np.int64)])
            self.births_count = np.concatenate([self.births_count, np.zeros(b, dtype=np.int64)])
            self.gave_this_step = np.concatenate([self.gave_this_step, np.zeros(b, dtype=bool)])
            self.records.extend({} for _ in range(b))
            for u in new_uids.tolist():
                self.holders[u] = set()
            self.births_total += b
        n_new = m + b
        self.n_sites = n_new
        if len(dead) or b:
            self.index_of = {int(u): i for i, u in enumerate(self.uid.tolist())}
        self.n_after.append(n_new)

        # Guards (no verdict on a violation); N = 0 is an extinction.
        if n_new != n - len(dead) + b or len(self.strategy) != n_new:
            raise RuntimeError(f"N after != N before - deaths + births at step {self.step_index}: no verdict")
        if b:
            self._check_energy(float(self.store.sum()), energy_survivors, "births")
        parent_counts = np.bincount(self.strategy[parents], minlength=N_STRATEGIES) if b else np.zeros(
            N_STRATEGIES, dtype=np.int64)
        expected_counts = (counts_before - np.bincount(dead_strategy, minlength=N_STRATEGIES) + parent_counts
                           - np.bincount(np.asarray(mutated_from, dtype=np.int64), minlength=N_STRATEGIES)
                           + np.bincount(np.asarray(mutated_to, dtype=np.int64), minlength=N_STRATEGIES))
        if not np.array_equal(np.bincount(self.strategy, minlength=N_STRATEGIES), expected_counts):
            raise RuntimeError(f"strategy counts do not follow deaths, births and mutations at step "
                               f"{self.step_index}: no verdict")
        if n_new == 0:
            self.extinct_step = self.step_index + 1
            return
        if n_new > N_MAX:
            raise RuntimeError(f"N = {n_new} above {N_MAX} at step {self.step_index}: no verdict")
        if float(self.store.min()) < self.sigma or not np.all(np.isfinite(self.store)):
            raise RuntimeError(f"a store below the line or not finite after step {self.step_index}: no verdict")
        if float(self.store.sum()) > ENERGY_MAX * (1.0 + ENERGY_TOL):
            raise RuntimeError(f"total store {self.store.sum():.6g} above {ENERGY_MAX} at step {self.step_index}")
        self._check_identity()


class PopulationTest(PopulationMixin, StarvationLumpyFoodFailedHelpAsyncModel):
    """Test, p0 and unconditional-sharing arms."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_energy_store_birth_cost"
            "_lumpy_food_starvation_variable_population")


class PopulationShuffled(PopulationMixin, StarvationLumpyFoodShuffledFailedHelpAsyncModel):
    """Shuffled-memory control."""

    name = ("direct_reciprocity_well_mixed_async_alternating_failed_help_bounded_memory_shuffled_memory_energy_store"
            "_birth_cost_lumpy_food_starvation_variable_population")

    def _record_source(self, actor: int, partner: int) -> int:
        others = self._redirect_candidates(actor, partner)
        late = self.step_index >= self.late_start
        self.redirect_candidates_sum += len(others)
        self.redirect_reads += 1
        if late:
            self.redirect_candidates_sum_late += len(others)
        if not others:
            if late:
                self.default_reads_late += 1
            return NO_RECORD
        if late:
            self.redirected_reads_late += 1
        return others[int(self.shuffle_rng.integers(0, len(others)))]
