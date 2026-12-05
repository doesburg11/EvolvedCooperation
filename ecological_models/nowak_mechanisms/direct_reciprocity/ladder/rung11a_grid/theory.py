#!/usr/bin/env python3
"""Rung 11a theory screen: who meets whom on a grid with random movement (drafted 2026-12-05, after rung 10).

Rung 11a's planned change (ladder plan): individuals live on a grid and meet whoever is near, so partner persistence
is no longer a parameter; offspring are placed at random (global births). Food stays as in rung 10 (random over the
living; local grass comes at rung 12). This screen simulates only positions, pairs and the partner memory (no
energy, strategies or gifts), to choose the grid size and the movement probability before any model is written.

Candidate rules:
- an L x L torus; any number of individuals per cell;
- movement: each step every individual, with probability m, moves one cell to one of its 4 von Neumann neighbours
  (uniform), independently of its partner;
- pairing after movement, in two variants:
  "keep": a pair of the previous step whose members are both alive and still within Chebyshev distance 1 (the same
  cell or one of the 8 around it) stays together; every other individual is free; free individuals are visited in
  random order and each picks a random free, still unpaired individual within distance 1 (none: unpaired);
  "rematch": no pair is kept; everyone is free (the spatial counterpart of rung 10's p0 arm);
- turnover: rung 10's populations lose and gain about 7-9 individuals per step at N = 480-1,730 (deaths = births),
  so each step every individual dies independently with probability d = 8 / N (expected count 8) and is replaced by
  a newborn at a random cell (N fixed in the screen; empty memory, no partner);
- memory: rung 6b's rule (records of at most M = 5 partners, the least recently met forgotten first; a kept pair
  refreshes its record; records of the dead are deleted).

Measured per setting (after a burn-in): the share of pairs whose members are both alive that are kept (the
realized persistence, to compare with rung 10's w = 0.9), the mean algorithmic pairing-episode length (in the
rematch variant every episode ends at the next matching, even if the same two pair again), the share of individuals
unpaired, new pairs per individual-step, and the share of new pairs whose members both remember each other (rung
6b's re-meeting counter; rung 10: 0.007 in the test arm, 0.003 in the p0 arm).

Not represented: energy, strategies, gifts, deaths that depend on stores, population size changing with food, and
any effect of space on food (rung 12).

Run from the repo root (about 15 min on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11a_grid.theory
"""

from __future__ import annotations

from collections import defaultdict
from multiprocessing import Pool

import numpy as np

SIDES = (30, 40, 60)
POPULATIONS = (480, 1000, 1530, 2000)
MOVES = (0.0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0)
MODES = ("keep", "rematch")
DEATHS_PER_STEP = 8.0
CAPACITY = 5
STEPS = 6_000
BURN = 1_000
SEED = 7
DIRS = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)])


def sim(task):
    side, n, m, mode = task
    rng = np.random.default_rng([SEED, side, n, int(m * 1000), MODES.index(mode)])
    x = rng.integers(0, side, n)
    y = rng.integers(0, side, n)
    uid = np.arange(n)
    next_uid = n
    partner = np.full(n, -1)
    memory = [[] for _ in range(n)]  # partner uids, most recent first
    holders = defaultdict(set)  # uid -> sites that remember it
    d = DEATHS_PER_STEP / n
    measured = 0
    alive_pairs = kept_pairs = 0
    unpaired = 0
    new_pairs = remeet = 0
    lengths = []
    length = {}  # (site a, site b) with a < b -> steps together

    def remember(i, j):
        u = int(uid[j])
        mem = memory[i]
        if u in mem:
            mem.remove(u)
        mem.insert(0, u)
        holders[u].add(i)
        if len(mem) > CAPACITY:
            old = mem.pop()
            holders[old].discard(i)

    for t in range(STEPS):
        meas = t >= BURN
        # Turnover: random deaths replaced by newborns at random cells.
        dead = np.flatnonzero(rng.random(n) < d)
        for i in dead.tolist():
            u = int(uid[i])
            for h in holders.pop(u, set()):
                if u in memory[h]:
                    memory[h].remove(u)
            for v in memory[i]:
                holders[v].discard(i)
            memory[i] = []
            j = partner[i]
            if j >= 0:
                partner[j] = -1
                key = (min(i, j), max(i, j))
                if meas and key in length:
                    lengths.append(length[key])
                length.pop(key, None)
            partner[i] = -1
            uid[i] = next_uid
            next_uid += 1
            x[i] = rng.integers(0, side)
            y[i] = rng.integers(0, side)
        # Movement.
        movers = np.flatnonzero(rng.random(n) < m)
        if len(movers):
            step = DIRS[rng.integers(0, 4, len(movers))]
            x[movers] = (x[movers] + step[:, 0]) % side
            y[movers] = (y[movers] + step[:, 1]) % side
        # Kept pairs.
        old_pairs = [(i, int(partner[i])) for i in range(n) if partner[i] > i]
        new_partner = np.full(n, -1)
        for i, j in old_pairs:
            dx = abs(int(x[i]) - int(x[j]))
            dy = abs(int(y[i]) - int(y[j]))
            near = min(dx, side - dx) <= 1 and min(dy, side - dy) <= 1
            if meas:
                alive_pairs += 1
            if mode == "keep" and near:
                new_partner[i], new_partner[j] = j, i
                if meas:
                    kept_pairs += 1
                length[(i, j)] += 1
                remember(i, j)
                remember(j, i)
            else:
                if meas:
                    lengths.append(length[(i, j)])
                length.pop((i, j), None)
        # Free individuals pair with a random free neighbour.
        cells = defaultdict(list)
        free = np.flatnonzero(new_partner < 0)
        for i in free.tolist():
            cells[(int(x[i]), int(y[i]))].append(i)
        for i in rng.permutation(free).tolist():
            if new_partner[i] >= 0:
                continue
            cand = []
            xi, yi = int(x[i]), int(y[i])
            for ox in (-1, 0, 1):
                for oy in (-1, 0, 1):
                    for j in cells.get(((xi + ox) % side, (yi + oy) % side), ()):
                        if j != i and new_partner[j] < 0:
                            cand.append(j)
            if not cand:
                continue
            j = cand[rng.integers(0, len(cand))]
            new_partner[i], new_partner[j] = j, i
            if meas:
                new_pairs += 1
                if int(uid[j]) in memory[i] and int(uid[i]) in memory[j]:
                    remeet += 1
            remember(i, j)
            remember(j, i)
            length[(min(i, j), max(i, j))] = 1
        partner = new_partner
        if meas:
            measured += 1
            unpaired += int(np.sum(partner < 0))

    return {"side": side, "n": n, "m": m, "mode": mode,
            "kept": kept_pairs / max(1, alive_pairs) if mode == "keep" else 0.0,
            "length": float(np.mean(lengths)) if lengths else float("nan"),
            "unpaired": unpaired / (measured * n),
            "new_per_ind_step": new_pairs / (measured * n),
            "remeet": remeet / max(1, new_pairs),
            "density": n / side ** 2}


def main() -> None:
    tasks = [(s, n, m, mode) for s in SIDES for n in POPULATIONS for m in MOVES for mode in MODES]
    with Pool(16) as pool:
        rows = pool.map(sim, tasks)
    print(f"Grid pairing screen: {STEPS:,} steps, measured after {BURN:,}; turnover: independent deaths, expected"
          f" {DEATHS_PER_STEP:.0f} per step, replaced at random cells; memory {CAPACITY} partners; seed {SEED}")
    print("kept = share of pairs (both alive) kept; length = mean partnership length in steps (pairs ended by a move or"
          " a death); unpaired = share of individual-steps unpaired; new = new pairs per individual-step; remeet ="
          " share of new pairs whose members both remember each other")
    for s in SIDES:
        for n in POPULATIONS:
            print(f"\nL = {s}, N = {n} (density {n / s ** 2:.2f} per cell, {9 * n / s ** 2:.1f} per neighbourhood)")
            for mode in MODES:
                for r in (r for r in rows if r["side"] == s and r["n"] == n and r["mode"] == mode):
                    print(f"  {mode:7s} m = {r['m']:4.2f}: kept {r['kept']:.3f}, length {r['length']:7.1f},"
                          f" unpaired {r['unpaired']:.3f}, new {r['new_per_ind_step']:.3f}, remeet {r['remeet']:.3f}")


if __name__ == "__main__":
    main()
