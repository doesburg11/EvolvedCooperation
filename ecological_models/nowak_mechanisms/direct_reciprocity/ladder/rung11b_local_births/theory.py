#!/usr/bin/env python3
"""Rung 11b theory screen: how related partners become when offspring are placed next to the parent (drafted
2026-12-06, after rung 11a).

Rung 11b's planned change (ladder plan): local births (offspring next to the parent), registered as a 2 x 2 of
memory intact / shuffled x global / local births. Local births open the kin and network routes: a cooperator's
partners may be its relatives, so unconditional or wrongly conditioned giving can pay through relatedness alone.
The danger for the definition is the shuffled control: if partners are related enough, shuffled reciprocators (and
ALLC) could keep cooperation without intact dyadic memory. This screen measures that relatedness before any model
is written.

Simulated: rung 11a's positions, movement and pairing (30 x 30 torus, movement probability m, pairs kept while
within Chebyshev distance 1, random-neighbour matching), neutral demography at fixed N (each step every individual
dies independently with probability d / N, expected count d; the same number of newborns is then produced by
parents drawn uniformly from the survivors), and family labels: a newborn inherits its parent's family unless it
mutates (probability 0.01, rung 5's rate; in the model a mutant always gets a different strategy), in which case it
founds a new family. No energy, strategies or gifts.

Placement rules screened:
- "global": newborn on a uniformly random cell (rung 11a);
- "cell": newborn on its parent's cell;
- "block": newborn on a uniformly random cell of the parent's 3 x 3 block (parent's cell included).

Densities: rung 11a's measured levels, N = 1,390 with d = 7.7 deaths per step (test-like) and N = 482 with
d = 9.0 (control-like).

Measured after a burn-in (identity by descent, IBD, = same family):
- r_partner: (P(IBD | paired at a step) - Q) / (1 - Q), with Q the probability that two distinct random
  individuals are IBD (family-identity assortment: excess shared descent since the last mutation);
  pooled over pair-steps;
- r_new: the same over newly formed pairs only;
- r_neighbour: the same over all unordered pairs within distance 1, sampled every 100 steps;
- parent-offspring share of pair-steps; unpaired share; retention.

Run from the repo root (about 3 min on 16 processes):
./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung11b_local_births.theory
"""

from __future__ import annotations

from collections import defaultdict
from multiprocessing import Pool

import numpy as np

SIDE = 30
DENSITIES = ((1390, 7.7), (482, 9.0))
PLACEMENTS = ("global", "cell", "block")
MOVES = (0.05, 0.2, 0.5)
SEEDS = (11, 12)
MUTATION = 0.01
STEPS = 60_000
BURN = 20_000
SAMPLE_EVERY = 100
DIRS = np.array([(1, 0), (-1, 0), (0, 1), (0, -1)])


def near(x1, y1, x2, y2):
    dx = abs(x1 - x2)
    dy = abs(y1 - y2)
    return min(dx, SIDE - dx) <= 1 and min(dy, SIDE - dy) <= 1


def sim(task):
    n, deaths, placement, m, seed = task
    rng = np.random.default_rng([seed, n, PLACEMENTS.index(placement), int(m * 1000)])
    x = rng.integers(0, SIDE, n)
    y = rng.integers(0, SIDE, n)
    family = np.arange(n)
    next_family = n
    uid = np.arange(n)
    parent_uid = np.full(n, -1)
    next_uid = n
    partner = np.full(n, -1)
    d = deaths / n
    pair_steps = ibd_pair = po_pair = 0
    new_pairs = ibd_new = 0
    q_pair_sum = q_new_sum = 0.0
    nb_pairs = nb_ibd = 0
    q_nb_sum = 0.0
    alive_pairs = kept_pairs = 0
    unpaired = measured = 0

    def q_of(fam):
        counts = np.bincount(fam)
        return float((counts * (counts - 1)).sum()) / (len(fam) * (len(fam) - 1))

    for t in range(STEPS):
        meas = t >= BURN
        # Deaths, then as many births from survivors (indices of the dead are reused for newborns).
        dead = np.flatnonzero(rng.random(n) < d)
        if len(dead):
            alive = np.ones(n, dtype=bool)
            alive[dead] = False
            for i in dead.tolist():
                j = partner[i]
                if j >= 0:
                    partner[j] = -1
                partner[i] = -1
            survivors = np.flatnonzero(alive)
            parents = survivors[rng.integers(0, len(survivors), len(dead))]
            px, py = x[parents].copy(), y[parents].copy()
            pfam, puid = family[parents].copy(), uid[parents].copy()
            for k, i in enumerate(dead.tolist()):
                if rng.random() < MUTATION:
                    family[i] = next_family
                    next_family += 1
                else:
                    family[i] = pfam[k]
                uid[i] = next_uid
                next_uid += 1
                parent_uid[i] = puid[k]
                if placement == "global":
                    x[i], y[i] = rng.integers(0, SIDE), rng.integers(0, SIDE)
                elif placement == "cell":
                    x[i], y[i] = px[k], py[k]
                else:
                    x[i] = (px[k] + rng.integers(-1, 2)) % SIDE
                    y[i] = (py[k] + rng.integers(-1, 2)) % SIDE
        # Movement.
        movers = np.flatnonzero(rng.random(n) < m)
        if len(movers):
            step = DIRS[rng.integers(0, 4, len(movers))]
            x[movers] = (x[movers] + step[:, 0]) % SIDE
            y[movers] = (y[movers] + step[:, 1]) % SIDE
        q = q_of(family) if meas else 0.0
        # Neighbour relatedness (sampled).
        if meas and t % SAMPLE_EVERY == 0:
            cells = defaultdict(list)
            for i in range(n):
                cells[(int(x[i]), int(y[i]))].append(i)
            for i in range(n):
                xi, yi = int(x[i]), int(y[i])
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1):
                        for j in cells.get(((xi + ox) % SIDE, (yi + oy) % SIDE), ()):
                            if j > i:
                                nb_pairs += 1
                                nb_ibd += int(family[i] == family[j])
                                q_nb_sum += q
        # Kept pairs.
        new_partner = np.full(n, -1)
        for i in range(n):
            j = int(partner[i])
            if j > i:
                if meas:
                    alive_pairs += 1
                if near(int(x[i]), int(y[i]), int(x[j]), int(y[j])):
                    new_partner[i], new_partner[j] = j, i
                    if meas:
                        kept_pairs += 1
        # Matching of the free.
        cells = defaultdict(list)
        free = np.flatnonzero(new_partner < 0)
        for i in free.tolist():
            cells[(int(x[i]), int(y[i]))].append(i)
        for i in rng.permutation(free).tolist():
            if new_partner[i] >= 0:
                continue
            xi, yi = int(x[i]), int(y[i])
            cand = [j for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    for j in cells.get(((xi + ox) % SIDE, (yi + oy) % SIDE), ())
                    if j != i and new_partner[j] < 0]
            if not cand:
                continue
            j = cand[rng.integers(0, len(cand))]
            new_partner[i], new_partner[j] = j, i
            if meas:
                new_pairs += 1
                ibd_new += int(family[i] == family[j])
                q_new_sum += q
        partner = new_partner
        if meas:
            measured += 1
            unpaired += int((partner < 0).sum())
            for i in range(n):
                j = int(partner[i])
                if j > i:
                    pair_steps += 1
                    ibd_pair += int(family[i] == family[j])
                    po_pair += int(parent_uid[i] == uid[j] or parent_uid[j] == uid[i])
                    q_pair_sum += q

    def rel(ibd, total, qsum):
        if total == 0:
            return float("nan")
        p, qq = ibd / total, qsum / total
        return (p - qq) / (1 - qq)

    return {"n": n, "deaths": deaths, "placement": placement, "m": m, "seed": seed,
            "r_partner": rel(ibd_pair, pair_steps, q_pair_sum),
            "r_new": rel(ibd_new, new_pairs, q_new_sum),
            "r_neighbour": rel(nb_ibd, nb_pairs, q_nb_sum),
            "q": q_pair_sum / max(1, pair_steps),
            "families": int(len(np.unique(family))),
            "po_share": po_pair / max(1, pair_steps),
            "unpaired": unpaired / (measured * n),
            "retention": kept_pairs / max(1, alive_pairs)}


def main() -> None:
    tasks = [(n, d, p, m, s) for n, d in DENSITIES for p in PLACEMENTS for m in MOVES for s in SEEDS]
    tasks.sort(key=lambda t: -t[0])
    with Pool(16) as pool:
        rows = pool.map(sim, tasks)
    print(f"Local-births relatedness screen: L = {SIDE}, {STEPS:,} steps, measured after {BURN:,}; neutral"
          f" demography at fixed N; mutation {MUTATION} founds a new family; seeds {SEEDS}")
    print("r_* = (P(same family) - Q) / (1 - Q) over pair-steps (partner), new pairs (new) and pairs within distance 1"
          " (neighbour, every 100 steps); Q = random-pair IBD; po = parent-offspring share of pair-steps")
    for n, d in DENSITIES:
        print(f"\nN = {n}, deaths {d} per step")
        for p in PLACEMENTS:
            for m in MOVES:
                rs = [r for r in rows if r["n"] == n and r["placement"] == p and r["m"] == m]

                def f(k, fmt="{:.3f}"):
                    v = [r[k] for r in rs]
                    return "/".join(fmt.format(a) for a in v)
                print(f"  {p:6s} m = {m:4.2f}: r_partner {f('r_partner')}, r_new {f('r_new')}, r_neighbour"
                      f" {f('r_neighbour')}, Q {f('q')}, families {f('families', '{}')}, po {f('po_share')},"
                      f" unpaired {f('unpaired')}, retention {f('retention')}")


if __name__ == "__main__":
    main()
