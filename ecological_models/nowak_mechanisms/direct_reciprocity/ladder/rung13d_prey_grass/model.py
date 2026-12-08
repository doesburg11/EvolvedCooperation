"""Rung 13d: prey that eat grass and starve, on top of rung 11b's models.

Pre-registration: ../README.md, section "Rung 13d" (agreed 2026-12-08).

`PreyGrassMixin` is rung 13c's prey rule (prey that breed and move, rung 13a's capture) with the crowding limit
replaced by food. Prey are individuals with a cell and an energy store in [0, `prey_store_cap`], kept in order of
appearance (`prey_cell`, `prey_store`). Every cell holds grass (rung 12's: 0 at the start, regrowth g =
`food_per_step` / cells per step, cap `grass_cap`). Predators do not eat grass. Before the first step `prey_start`
prey are placed on distinct cells (one food-stream call without replacement, as rung 13b) with a full store; their
order is the order in which that call returns the cells.

A step's food phase (rung 10's place: after the turns, with the positions of that step, before the store update),
with S the prey standing at its start:

0. movement: one food-stream call draws a uniform for each prey in order (no call when S = 0); the prey with a
   uniform below `prey_move_probability` move; one food-stream call draws a direction for each mover (no call
   without movers; rung 11a's DIRECTIONS, torus);
1. births and immigrants: one food-stream call draws a uniform for each prey in order (no call when S = 0); the
   prey with a uniform below `prey_birth_rate` bear one offspring each. A parent's store is halved; its offspring
   gets the same amount. One food-stream call draws a uniformly random cell for each offspring (in the parents'
   order) and then for each of the `prey_immigrants` immigrants, who carry a full store. Offspring and immigrants
   are appended in that order;
2. capture, rung 13a's rule: for every cell that holds prey and at least one predator, in increasing cell index,
   one food-stream call draws for each prey on the cell a uniformly random predator on the cell (with replacement;
   predators in index order); each draw gives that predator L units; the prey are removed;
3. grazing: every cell regrows g up to the cap. On every cell with prey the cell's grass is divided equally among
   the prey on it; each eats its share up to the room in its store; the grass eaten is taken from the cell and the
   rest stays. A cell's grass that comes out below 0 by rounding is set to 0;
4. need and starvation: m = `prey_need_cells` x g is taken from every store. A prey whose store is then below
   -STARVE_TOL dies; a store from -STARVE_TOL up to 0 is set to 0 (the amounts added this way are the step's
   correction).

No crowding limit. Grazing and starvation use no random draws. A cell's index is x * side + y. This is the rule of
`screen.py` (the pilot) at a need of 1 g.

Checks every step (otherwise RuntimeError, no verdict): the incoming state (shapes, types, cells in range, stores
and grass within [0, cap], prey standing = appeared - caught - starved); movement leaves the number of prey
unchanged and every mover ends at distance 1; a birth leaves the sum of the stores unchanged; units handed out =
L x prey caught; no prey stands on a cell with a predator after the food phase; grass before + regrowth kept -
eaten = grass after and every cell within [0, cap]; every store within [0, cap]; the stores' balance (stores before
+ cap x immigrants + grass eaten - stores of the prey caught - stores of the prey starved, taken after grazing and
before the need - need paid by the survivors + correction = stores after); residuals at most BALANCE_TOL.

Bounds. With E the sum of the prey stores after a food phase and S the prey standing: E(t+1) <= E(t) + cap x
immigrants + grass_cap x cells - m x S(t+1) and E <= cap x S, so E <= PREY_ENERGY_BOUND = 162,900 and S <=
PREY_BOUND = 81,450 (see the README for the correction). At most 2 S + immigrants prey can be caught in a step, so
by rung 13b's argument the predators' total store stays at or below ENERGY_BOUND = 325,810,000 and N at or below
N_BOUND = 13,032,400. All four are enforced; the last two by rung 10's `_demography`, whose module constants are
swapped during that call only (as rung 13b).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np

from ..rung7b_birth_cost.model import N_STRATEGIES
from ..rung10_population import model as m10
from ..rung11a_grid.model import DIRECTIONS
from ..rung11b_local_births import model as m11b

FOOD_SOURCE = "prey_grass"
STARVE_TOL = 1e-9
BALANCE_TOL = 1e-6
PREY_ENERGY_BOUND = 162_900.0
PREY_BOUND = 81_450
ENERGY_BOUND = 325_810_000.0
N_BOUND = 13_032_400

INT_COUNTERS = ("born", "caught", "starved", "standing", "move_steps", "moves", "caught_after_move", "grazers",
                "grazers_sharing", "steps")
FLOAT_COUNTERS = ("grass_standing", "grass_eaten", "grass_kept", "grass_lost", "store", "caught_store",
                  "starved_store", "need_paid", "correction", "grass_floor")


def _number(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)


class PreyGrassMixin:
    def __init__(self, cfg: dict[str, Any]):
        if cfg["food_source"] != FOOD_SOURCE:
            raise ValueError(f"food_source must be {FOOD_SOURCE!r}")
        rho, mu, cap, store_cap = (cfg["prey_birth_rate"], cfg["prey_move_probability"], cfg["grass_cap"],
                                   cfg["prey_store_cap"])
        imm, start, need_cells = cfg["prey_immigrants"], cfg["prey_start"], cfg["prey_need_cells"]
        if not (_number(rho) and 0.0 <= rho <= 1.0 and _number(mu) and 0.0 <= mu <= 1.0):
            raise ValueError("prey_birth_rate and prey_move_probability must be in [0, 1]")
        if not (_number(cap) and cap > 0.0 and _number(store_cap) and store_cap > 0.0):
            raise ValueError("grass_cap and prey_store_cap must be finite numbers > 0")
        if not all(type(v) is int for v in (imm, start, need_cells)) or imm < 0 or start < 0 or need_cells < 1:
            raise ValueError("prey_immigrants, prey_start and prey_need_cells must be whole numbers (need >= 1)")
        super().__init__(cfg)
        self.cells = self.side * self.side
        if start > self.cells:
            raise ValueError("prey_start above the number of cells")
        self.prey_value = int(self.catch_size)  # L
        self.prey_birth_rate = float(rho)
        self.prey_move_probability = float(mu)
        self.prey_immigrants = imm
        self.prey_start = start
        self.grass_cap = float(cap)
        self.prey_store_cap = float(store_cap)
        self.prey_need_cells = need_cells
        self.potential_per_step = int(self.food_per_step)  # F; `food_per_step` is overwritten every step
        self.regrowth = self.potential_per_step / self.cells  # g
        self.prey_need = need_cells * self.regrowth  # m
        # The bounds of the module text, from this configuration; they must not exceed the registered constants.
        inflow = self.prey_store_cap * imm + self.grass_cap * self.cells
        e_prey = inflow * self.prey_store_cap / self.prey_need
        s_prey = (e_prey + inflow) / self.prey_need
        max_inflow = self.prey_value * (2 * PREY_BOUND + imm)
        if not self.prey_need > 0.0 or e_prey > PREY_ENERGY_BOUND * (1.0 + 1e-12) \
                or s_prey > PREY_BOUND * (1.0 + 1e-12) or start > PREY_BOUND \
                or start * self.prey_store_cap > PREY_ENERGY_BOUND \
                or max(max_inflow / self.leak, float(self.store.sum())) > ENERGY_BOUND * (1.0 + m10.ENERGY_TOL) \
                or ENERGY_BOUND / self.sigma > N_BOUND * (1.0 + 1e-12):
            raise ValueError("the bounds on the prey, the total store and N do not follow for this configuration")
        if start:
            self.prey_cell = self.food_rng.choice(self.cells, size=start, replace=False).astype(np.int64)
        else:
            self.prey_cell = np.zeros(0, dtype=np.int64)
        self.prey_store = np.full(start, self.prey_store_cap)
        self.grass = np.zeros(self.cells)
        self.prey_appeared = start
        self.prey_immigrated = 0
        self.count = {k: 0 for k in INT_COUNTERS} | {k: 0.0 for k in FLOAT_COUNTERS}
        self.count_late = dict(self.count)
        self.prey_predator_weighted = 0
        self.fed_individual_steps = 0
        self.prey_first_zero_step = None  # first step (index) after whose food phase no prey stood
        self.prey_zero_steps = 0
        self.prey_standing_min = start
        self.prey_standing_max = start
        self.prey_standing_max_step = -1  # step (index) at which the highest number stood; -1: the start
        self.prey_store_sum_max = float(self.prey_store.sum())
        self.grass_residual_max = 0.0
        self.store_residual_max = 0.0
        self.birth_residual_max = 0.0
        self.store_total_max = float(self.store.sum())

    # A step's contribution to the whole-run and (in the late window) the late counters.
    def _add(self, **values) -> None:
        late = self.step_index >= self.late_start
        for key, value in values.items():
            self.count[key] += value
            if late:
                self.count_late[key] += value

    def _check_incoming(self) -> None:
        pc, ps, grass = self.prey_cell, self.prey_store, self.grass
        ok = (isinstance(pc, np.ndarray) and isinstance(ps, np.ndarray) and isinstance(grass, np.ndarray)
              and pc.dtype == np.int64 and ps.dtype == np.float64 and grass.dtype == np.float64
              and pc.ndim == 1 and ps.shape == pc.shape and grass.shape == (self.cells,)
              and len(pc) == self.prey_appeared - self.count["caught"] - self.count["starved"]
              and len(pc) <= PREY_BOUND
              and bool(np.isfinite(ps).all()) and bool(np.isfinite(grass).all())
              and float(grass.min()) >= 0.0 and float(grass.max()) <= self.grass_cap)
        if ok and len(pc):
            ok = 0 <= int(pc.min()) and int(pc.max()) < self.cells \
                and float(ps.min()) >= 0.0 and float(ps.max()) <= self.prey_store_cap
        if not ok:
            raise RuntimeError(f"invalid prey or grass state before the food phase at step {self.step_index}: "
                               f"no verdict")

    def _move_prey(self, pc: np.ndarray, occupants: np.ndarray) -> tuple[np.ndarray, int, int]:
        """Step 0. Returns the cells after the movement, the number of movers and how many ended on a cell with a
        predator."""
        standing = len(pc)
        if not standing:
            return pc, 0, 0
        movers = np.flatnonzero(self.food_rng.random(standing) < self.prey_move_probability)
        if not len(movers):
            return pc, 0, 0
        d = DIRECTIONS[self.food_rng.integers(0, 4, size=len(movers))]
        x0, y0 = pc[movers] // self.side, pc[movers] % self.side
        x1, y1 = (x0 + d[:, 0]) % self.side, (y0 + d[:, 1]) % self.side
        dx, dy = np.abs(x1 - x0), np.abs(y1 - y0)
        distance = np.minimum(dx, self.side - dx) + np.minimum(dy, self.side - dy)
        target = x1 * self.side + y1
        out = pc.copy()
        out[movers] = target
        if not (distance == 1).all() or len(out) != standing or int(out.min()) < 0 or int(out.max()) >= self.cells:
            raise RuntimeError(f"invalid prey movement at step {self.step_index}: no verdict")
        return out, len(movers), int(np.count_nonzero(occupants[target] > 0))

    def _draw_food(self):
        n = self.n_sites
        rng = self.food_rng
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        self._check_incoming()
        pc, ps = self.prey_cell, self.prey_store
        standing = len(pc)
        stores_before = float(ps.sum())
        grass_before = float(self.grass.sum())
        # 0. movement
        pc, moves, moved_onto_predator = self._move_prey(pc, occupants)
        # 1. births and immigrants
        born = 0
        child_store = np.zeros(0)
        if standing:
            parents = np.flatnonzero(rng.random(standing) < self.prey_birth_rate)
            born = len(parents)
            ps = ps.copy()
            ps[parents] *= 0.5
            child_store = ps[parents].copy()
        arrivals = born + self.prey_immigrants
        if arrivals:
            new_cells = rng.integers(0, self.cells, size=arrivals)
            pc = np.concatenate([pc, new_cells])
            ps = np.concatenate([ps, child_store, np.full(self.prey_immigrants, self.prey_store_cap)])
        immigrant_stores = self.prey_store_cap * self.prey_immigrants
        birth_residual = abs(float(ps.sum()) - stores_before - immigrant_stores)
        # 2. capture
        order = np.argsort(cell, kind="stable")
        starts = np.concatenate([[0], np.cumsum(occupants)])
        catches = np.zeros(n, dtype=np.int64)
        hit = occupants[pc] > 0
        caught = int(hit.sum())
        caught_store = float(ps[hit].sum())
        weighted = 0
        if caught:
            on_cell = np.bincount(pc[hit], minlength=self.cells)
            for c in np.flatnonzero(on_cell):
                members = order[starts[c]:starts[c + 1]]
                k = int(on_cell[c])
                winners = members[rng.integers(0, len(members), size=k)]
                np.add.at(catches, winners, 1)
                weighted += k * len(members)
            pc, ps = pc[~hit], ps[~hit]
        units = catches * self.prey_value
        total = int(units.sum())
        # 3. grazing
        grass = np.minimum(self.grass + self.regrowth, self.grass_cap)
        kept = float(grass.sum()) - grass_before
        grazers = len(pc)
        eaten = 0.0
        floor = 0.0
        sharing = 0
        if grazers:
            k = np.bincount(pc, minlength=self.cells)
            eat = np.minimum(grass[pc] / k[pc], self.prey_store_cap - ps)
            ps = ps + eat
            grass -= np.bincount(pc, weights=eat, minlength=self.cells)
            floor = float(-np.minimum(grass, 0.0).sum())
            np.maximum(grass, 0.0, out=grass)
            eaten = float(eat.sum())
            sharing = int(np.count_nonzero(k[pc] > 1))
        grass_after = float(grass.sum())
        grass_residual = abs(grass_before + kept - eaten - grass_after)
        # 4. need and starvation
        grazed = ps
        ps = grazed - self.prey_need
        alive = ps >= -STARVE_TOL
        starved = int(grazers - alive.sum())
        starved_store = float(grazed[~alive].sum())
        pc, ps = pc[alive], ps[alive]
        correction = float(-np.minimum(ps, 0.0).sum())
        ps = np.maximum(ps, 0.0)
        left = len(pc)
        need_paid = self.prey_need * left
        stores_after = float(ps.sum())
        store_residual = abs(stores_before + immigrant_stores + eaten - caught_store - starved_store - need_paid
                             + correction - stores_after)
        self.prey_cell, self.prey_store, self.grass = pc, ps, grass
        self.prey_appeared += arrivals
        self.prey_immigrated += self.prey_immigrants
        self._add(born=born, caught=caught, starved=starved, standing=left, move_steps=standing, moves=moves,
                  caught_after_move=moved_onto_predator, grazers=grazers, grazers_sharing=sharing, steps=1,
                  grass_standing=grass_after, grass_eaten=eaten, grass_kept=kept,
                  grass_lost=self.potential_per_step - kept, store=stores_after, caught_store=caught_store,
                  starved_store=starved_store, need_paid=need_paid, correction=correction, grass_floor=floor)
        self.grass_residual_max = max(self.grass_residual_max, grass_residual)
        self.store_residual_max = max(self.store_residual_max, store_residual)
        self.birth_residual_max = max(self.birth_residual_max, birth_residual)
        c = self.count
        if len(units) != n or int(catches.sum()) != caught or total != self.prey_value * caught \
                or born > standing or moves > standing or moved_onto_predator > min(moves, caught) \
                or caught + starved + left != standing + arrivals \
                or self.prey_appeared != c["caught"] + c["starved"] + left \
                or self.prey_appeared != self.prey_start + c["born"] + self.prey_immigrated \
                or (left and int(occupants[pc].max()) != 0):
            raise RuntimeError(f"prey balance violated at step {self.step_index}: no verdict")
        if not (birth_residual <= BALANCE_TOL and store_residual <= BALANCE_TOL
                and math.isfinite(stores_after) and correction <= STARVE_TOL * max(left, 1)
                and (not left or (float(ps.min()) >= 0.0 and float(ps.max()) <= self.prey_store_cap))
                and left <= PREY_BOUND and stores_after <= PREY_ENERGY_BOUND * (1.0 + 1e-12)):
            raise RuntimeError(f"prey stores violated at step {self.step_index} (residuals {birth_residual}, "
                               f"{store_residual}): no verdict")
        if not (grass_residual <= BALANCE_TOL and math.isfinite(grass_after) and float(grass.min()) >= 0.0
                and float(grass.max()) <= self.grass_cap
                and -BALANCE_TOL <= kept <= self.potential_per_step + BALANCE_TOL):
            raise RuntimeError(f"grass balance violated at step {self.step_index} (residual {grass_residual}): "
                               f"no verdict")
        self.prey_predator_weighted += weighted
        self.fed_individual_steps += int(np.count_nonzero(catches))
        self.food_by_strategy += np.bincount(self.strategy, weights=units, minlength=N_STRATEGIES).astype(np.int64)
        self.food_squared_sum += int(np.dot(units, units))
        self.prey_standing_min = min(self.prey_standing_min, left)
        if left > self.prey_standing_max:
            self.prey_standing_max, self.prey_standing_max_step = left, self.step_index
        self.prey_store_sum_max = max(self.prey_store_sum_max, stores_after)
        if left == 0:
            self.prey_zero_steps += 1
            if self.prey_first_zero_step is None:
                self.prey_first_zero_step = self.step_index
        self.food_per_step = total  # rung 10's fixed-inflow check is replaced by the balances above
        return units.astype(float)

    def _demography(self):
        # Rung 10's checks on N and on the total store, with this rung's bounds (see the module text).
        old = (m10.N_MAX, m10.ENERGY_MAX)
        m10.N_MAX, m10.ENERGY_MAX = N_BOUND, ENERGY_BOUND
        try:
            super()._demography()
        finally:
            m10.N_MAX, m10.ENERGY_MAX = old
        if self.extinct_step is None:
            self.store_total_max = max(self.store_total_max, float(self.store.sum()))


class PreyGrassGridTest(PreyGrassMixin, m11b.GridTest):
    """Test arm, random births, prey that breed, move, eat grass and starve."""


class PreyGrassGridShuffled(PreyGrassMixin, m11b.GridShuffled):
    """Shuffled-memory control, random births, prey that breed, move, eat grass and starve."""


class PreyGrassLocalTest(PreyGrassMixin, m11b.LocalTest):
    """Test arm, parent-cell births, prey that breed, move, eat grass and starve."""


class PreyGrassLocalShuffled(PreyGrassMixin, m11b.LocalShuffled):
    """Shuffled-memory control, parent-cell births, prey that breed, move, eat grass and starve."""
