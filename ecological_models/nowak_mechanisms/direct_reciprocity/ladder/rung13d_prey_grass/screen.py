#!/usr/bin/env python3
"""Rung 13d pilot screen: prey that eat grass and starve, on rung 13c's rule (drafted 2026-12-08; unregistered).

Rung 13c's prey breed (rate 0.3 per step, 5 immigrants per step), move (rate 0.2) and are held down by a
crowding limit (at most one prey on a predator-free cell). This pilot replaces the crowding limit by food: prey
carry an energy store, eat grass (rung 12's grass: every cell regrows g = 2000 / 900 units per step up to a cap
of 20), pay a need of NEED units per step and die when the store falls below zero (below -1e-9, see step 4). Everything else (rung 11b's
classes and configuration, predator movement 0.2, capture by a predator on the same cell, 20 units per prey
whatever its store) is as in rung 13c. Predators do not eat grass.

Prey are individuals (cell, store), kept in order of appearance. Rule of a step's food phase:
0. movement: as rung 13c (one uniform per prey; those below 0.2 move one cell, rung 11a's DIRECTIONS, torus);
1. births: one uniform per prey; those below RHO bear one offspring: the parent's store is halved and the
   offspring gets the other half, on a uniformly random cell; then M immigrants with a full store (20) on
   uniformly random cells (one food-stream call for the cells of offspring and immigrants);
2. capture: as rung 13a (every prey on a cell with a predator is caught by a random predator on that cell);
3. grazing: every cell regrows g up to the cap 20; on a cell with prey its grass is split equally among them and
   each eats its share up to the room in its store (store cap 20); what is not eaten stays on the cell;
4. need and starvation: every prey pays NEED; a prey whose store is then below -1e-9 dies (a store between
   -1e-9 and 0 is set to 0).
Start: P0 prey with full stores on distinct random cells (in the order drawn); grass 0. After grazing a cell's
grass is floored at 0 (rounding).

Variants: NEED in units of g (see VARIANTS). Four arms per variant (rung 11b's). Unregistered seeds.

Run from the repo root:
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung13d_prey_grass.screen full
"""

from __future__ import annotations

import sys
from multiprocessing import Pool

import numpy as np

from ..rung10_population import model as m10
from ..rung11a_grid.model import DIRECTIONS
from ..rung11b_local_births import run as r11b
from ..rung13b_prey_births import screen as s13b

PREY_VALUE = 20.0
P0 = 100
RHO = 0.3
MU = 0.2
IMMIGRANTS = 5
GRASS_CAP = 20.0
STORE_CAP = 20.0
G = 2000 / 900
STARVE_TOL = 1e-9
MODES = {"smoke": (3_000, (14990,)), "full": (50_000, (14990, 14991, 14992))}
ARMS = s13b.ARMS
VARIANTS = (1, 2, 4)  # NEED / g


class GrazingPreyMixin:
    need_factor = 1

    def __init__(self, cfg):
        super().__init__(cfg)
        self.cells = self.side * self.side
        self.need = self.need_factor * G
        self.prey_cell = self.food_rng.choice(self.cells, size=P0, replace=False).astype(np.int64)
        self.prey_store = np.full(P0, STORE_CAP)
        self.grass = np.zeros(self.cells)
        self.appeared = P0
        self.caught = 0
        self.starved = 0
        self.prey_extinct_step = None
        self.prey_min = P0
        self.prey_max = P0
        self.prey_max_step = -1
        self.late = dict(steps=0, caught=0, standing=0, born=0, lost=0, fed=0, ind=0, grass=0.0, eaten=0.0,
                         store=0.0, multi=0, caught_store=0.0,
                         grazers=0)
        self.standing_trace = []

    def _draw_food(self):
        n = self.n_sites
        rng = self.food_rng
        cell = self.x * self.side + self.y
        occupants = np.bincount(cell, minlength=self.cells)
        pc, ps = self.prey_cell, self.prey_store
        # 0. movement
        if len(pc):
            movers = np.flatnonzero(rng.random(len(pc)) < MU)
            if len(movers):
                d = DIRECTIONS[rng.integers(0, 4, size=len(movers))]
                x = (pc[movers] // self.side + d[:, 0]) % self.side
                y = (pc[movers] % self.side + d[:, 1]) % self.side
                pc[movers] = x * self.side + y
        # 1. births and immigrants
        born = 0
        if len(pc):
            parents = np.flatnonzero(rng.random(len(pc)) < RHO)
            born = len(parents)
            ps[parents] *= 0.5
            child_store = ps[parents].copy()
        else:
            child_store = np.zeros(0)
        arrivals = born + IMMIGRANTS
        if arrivals:
            new_cells = rng.integers(0, self.cells, size=arrivals)
            pc = np.concatenate([pc, new_cells])
            ps = np.concatenate([ps, child_store, np.full(IMMIGRANTS, STORE_CAP)])
        self.appeared += arrivals
        # 2. capture
        order = np.argsort(cell, kind="stable")
        starts = np.concatenate([[0], np.cumsum(occupants)])
        food = np.zeros(n)
        hit = occupants[pc] > 0
        caught = int(hit.sum())
        caught_store = float(ps[hit].sum())
        if caught:
            counts = np.bincount(pc[hit], minlength=self.cells)
            for c in np.flatnonzero(counts):
                members = order[starts[c]:starts[c + 1]]
                winners = members[rng.integers(0, len(members), size=int(counts[c]))]
                np.add.at(food, winners, PREY_VALUE)
            pc, ps = pc[~hit], ps[~hit]
        # 3. grazing
        self.grass = np.minimum(self.grass + G, GRASS_CAP)
        eaten = 0.0
        multi = 0
        grazers = len(pc)
        if len(pc):
            k = np.bincount(pc, minlength=self.cells)
            eat = np.minimum(self.grass[pc] / k[pc], STORE_CAP - ps)
            ps = ps + eat
            self.grass -= np.bincount(pc, weights=eat, minlength=self.cells)
            np.maximum(self.grass, 0.0, out=self.grass)
            eaten = float(eat.sum())
            multi = int(np.sum(k[pc] > 1))
        # 4. need and starvation
        ps = ps - self.need
        alive = ps >= -STARVE_TOL
        starved = int(len(ps) - alive.sum())
        pc, ps = pc[alive], np.maximum(ps[alive], 0.0)
        self.prey_cell, self.prey_store = pc, ps
        self.caught += caught
        self.starved += starved
        standing = len(pc)
        if self.appeared != self.caught + self.starved + standing:
            raise RuntimeError("prey balance violated")
        self.prey_min = min(self.prey_min, standing)
        if standing > self.prey_max:
            self.prey_max, self.prey_max_step = standing, self.step_index
        if standing == 0 and self.prey_extinct_step is None:
            self.prey_extinct_step = self.step_index
        if self.step_index % 1000 == 0:
            self.standing_trace.append((self.step_index, standing, n))
        if self.step_index >= self.late_start:
            d = self.late
            d["steps"] += 1; d["caught"] += caught; d["standing"] += standing; d["born"] += born  # noqa: E702
            d["lost"] += starved; d["fed"] += int(np.count_nonzero(food)); d["ind"] += n  # noqa: E702
            d["grass"] += float(self.grass.sum()); d["eaten"] += eaten; d["store"] += float(ps.sum())  # noqa: E702
            d["multi"] += multi; d["caught_store"] += caught_store; d["grazers"] += grazers  # noqa: E702
        self.food_per_step = float(food.sum())  # bypasses rung 10's fixed-inflow check (pilot only)
        return food


CLASSES = {(arm, f): type(f"Grazing{r11b.ARM_CLASS[arm].__name__}", (GrazingPreyMixin, r11b.ARM_CLASS[arm]),
                          {"need_factor": f}) for arm in ARMS for f in VARIANTS}


def job(task):
    arm, f, seed, steps = task
    m10.ENERGY_MAX, m10.N_MAX = 1e9, 10**7  # pilot only, in the worker (see rung 13b's screen)
    cfg = r11b.model_config(arm, seed, steps)
    model = CLASSES[arm, f](cfg)
    for _ in range(steps):
        model.step()
        if model.extinct_step is not None:
            break
    out = dict(arm=arm, rho=f, m=IMMIGRANTS, seed=seed, extinct=model.extinct_step,
               prey_extinct=model.prey_extinct_step, prey_min=model.prey_min, prey_max=model.prey_max,
               prey_max_step=model.prey_max_step,
               trace=model.standing_trace, late=model.late, n_end=model.n_sites)
    if model.extinct_step is None:
        model.food_per_step = 2000
        row = r11b.rung11a.build_row(model, r11b.RUNG11A_ARM[arm], seed, cfg)
        row.update(r11b.family_diagnostics(model))
        out.update({k: row[k] for k in (
            "final_mean_cooperation_rate", "final_reciprocal_strategy_frequency", "final_ALLD_frequency",
            "final_ALLC_frequency", "n_before_mean_late", "n_before_min", "n_before_max", "fam_r_pair_steps",
            "retention", "unpaired_share", "turnovers", "share_history", "pooled_cooperation_last_1000")})
    return out


def extra(o) -> str:
    d = o["late"]
    s = max(d["steps"], 1)
    st = max(d["standing"], 1)
    allc = f"  ALLC {o['final_ALLC_frequency']:.3f}" if o["extinct"] is None else ""
    return (f"{allc}  prey max {o['prey_max']} at step {o['prey_max_step']}  grass standing {d['grass'] / s:.0f} eaten/step {d['eaten'] / s:.0f} "
            f"mean store {d['store'] / st:.1f} caught store {d['caught_store'] / max(d['caught'], 1):.1f} "
            f"grazers sharing a cell {d['multi'] / max(d['grazers'], 1):.3f}")


def main() -> None:
    mode = sys.argv[1]
    steps, seeds = MODES[mode]
    tasks = [(a, f, s, steps) for f in VARIANTS for a in ARMS for s in seeds]
    with Pool(min(len(tasks), 16)) as pool:
        rows = pool.map(job, tasks, chunksize=1)
    print(f"Rung 13d pilot screen ({mode}): grazing prey on rung 13c's rule (rho {RHO}, mu {MU}, {IMMIGRANTS} "
          f"immigrants, no crowding limit); {steps:,} steps; seeds {seeds}; the column 'rho' below holds NEED / g; "
          f"'lost' is starved")
    for o in rows:
        print(s13b.line(o) + extra(o))


if __name__ == "__main__":
    main()
