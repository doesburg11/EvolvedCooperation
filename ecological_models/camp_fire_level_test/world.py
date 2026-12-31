"""The camp fire screen's world (same rules, same order of random draws), with what a level test needs.

The rules and constants are those of `camp_fire_screen/world.py`; they are imported, not copied, and that file is not edited.
Added here, none of which changes a rule of the world:
  - a state that is kept in arrays, so that a run can start from a saved population;
  - a lineage tag per predator (0 = resident, 1 and 2 = two tagged lineages), copied to the child at birth;
  - mutation that can be switched off per trait (fuel, following);
  - a trial that stops when both tagged lineages are lost or one of them holds the whole population;
  - immigrants: every `imm_every` steps one random predator becomes a never-helper or a half-helper, in turn.

With tags all 0, no immigrants and `fresh` followed by `advance`, the rows equal those of the screen's `simulate` (test).
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, FIELDS, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE, SPACE,
                                                      UPKEEP, _measure, _mutate, _near)

COLUMNS = len(FIELDS) + 2                      # the screen's fields, then the sizes of the tagged lineages 1 and 2
RUNNING, LOST, FIXED_1, FIXED_2, EXTINCT = 0, 1, 2, 3, 4   # how a run ended (RUNNING: it reached its last step)


def empty():
    """Arrays for one population: camp, energy, fuel, move, tag, prey."""
    return (np.zeros(SPACE, np.int64), np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE, np.int64),
            np.zeros(CAMPS))


@njit(cache=True)
def fresh(seed, start_fuel, mixed, camp, energy, fuel, move, tag, prey):
    """The screen's start: seven predators per camp, nobody follows. Seeds the generator; returns the number of predators."""
    np.random.seed(seed)
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD)
        fuel[i] = 0.0 if mixed and (i // CAMPS) % 2 == 1 else start_fuel
        move[i], tag[i] = 0.0, 0
    prey[:] = 0.6 * PREY_MAX
    return n


@njit(cache=True)
def advance(seed, k, hunt, places, fire, birth, mut_fuel, mut_move, camp, energy, fuel, move, tag, n, prey,
            steps, every, rows, stop_tags, marks, sizes, imm_every):
    """Runs the world on from the given population, in place. Returns (predators, last step, how it ended).

    seed < 0 goes on with the generator as it is (after `fresh`); otherwise the generator is seeded first.
    every > 0: one row per `every` steps (a multiple of DEPTH) in `rows`: the screen's fields and the two lineage sizes.
    stop_tags: stop as soon as both tagged lineages are lost (LOST) or one holds every predator (FIXED_1, FIXED_2).
    marks: steps, rising, at which the sizes of lineages 1 and 2 go into `sizes`; marks after the end get the sizes at the end.
    imm_every > 0: at every such step but the last, one random predator becomes an immigrant: in turn a never-helper
    (fuel 0, lineage 1) and a half-helper (half its fuel, lineage 2). Rows of that step are taken before it arrives.
    """
    if seed >= 0:
        np.random.seed(seed)
    alive = np.zeros(SPACE, np.bool_)
    anc = np.arange(SPACE)
    heat = np.zeros(CAMPS)
    order, size = np.arange(SPACE), np.zeros(CAMPS, np.int64)
    count = np.zeros(3, np.int64)
    for i in range(n):
        size[camp[i]] += 1
        count[tag[i]] += 1
    births, warmth, eaters = 0, 0.0, 0
    top = SAVE * UPKEEP
    mark, arrived, ended, t = 0, 0, RUNNING, 0
    for t in range(1, steps + 1):
        for g in range(CAMPS):
            prey[g] += PREY_GROWTH * prey[g] * (1 - prey[g] / PREY_MAX) + 0.001
        heat[:] = 0.0
        for i in range(n):
            if fuel[i] > 0:
                heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
        now = n
        for i in range(now):
            order[i] = i
        for i in range(now - 1, 0, -1):
            j = np.random.randint(i + 1)
            order[i], order[j] = order[j], order[i]
        for q in range(now):
            i = order[q]
            alive[i] = True
            h = heat[camp[i]] if fire == OWN else heat[camp[i]] + G0 * fuel[i]
            saved = min(top, h)
            warmth += saved
            eaters += 1
            energy[i] -= UPKEEP - saved + k * fuel[i]
            g = _near(camp[i], hunt)
            if prey[g] >= 1 and np.random.random() < CATCH * prey[g]:
                prey[g] -= 1
                energy[i] += PREY_ENERGY
            if energy[i] <= 0:
                alive[i] = False
                size[camp[i]] -= 1
                count[tag[i]] -= 1
                continue
            if energy[i] >= BIRTH and n < SPACE and n < places * CAMPS:
                energy[i] -= CHILD
                energy[n], alive[n], anc[n], tag[n] = CHILD, True, anc[i], tag[i]
                if birth == RANDOM_CAMP:
                    camp[n] = np.random.randint(CAMPS)
                else:
                    camp[n] = _near(camp[i], 1) if np.random.random() < LEAVE else camp[i]
                reach = 1
                while size[camp[n]] >= places:           # full: look near by, then further away
                    camp[n] = np.random.randint(CAMPS) if birth == RANDOM_CAMP else _near(camp[i], min(reach, SIDE // 2))
                    reach += 1
                size[camp[n]] += 1
                count[tag[n]] += 1
                fuel[n] = _mutate(fuel[i]) if mut_fuel else fuel[i]
                move[n] = _mutate(move[i]) if mut_move else move[i]
                births += 1
                n += 1
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                to = _near(camp[i], hunt)
                if min(top, heat[to] + G0 * fuel[i]) > min(top, h) and to != camp[i] and size[to] < places:
                    size[camp[i]] -= 1
                    size[to] += 1
                    camp[i] = to
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m], tag[m] = camp[i], energy[i], fuel[i], move[i], anc[i], tag[i]
                m += 1
        n = m
        if n < 2:
            ended = EXTINCT
            break
        if t % DEPTH == 0:
            if every > 0 and t % every == 0:
                heat[:] = 0.0
                for i in range(n):
                    heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
                row = rows[t // every - 1]
                _measure(n, camp, fuel, move, anc, heat, k, hunt, row[:len(FIELDS)])
                row[11], row[12] = warmth / eaters / top, births / eaters
                row[len(FIELDS)], row[len(FIELDS) + 1] = count[1], count[2]
                births, warmth, eaters = 0, 0.0, 0
            for i in range(n):
                anc[i] = i
        while mark < len(marks) and marks[mark] == t:
            sizes[mark, 0], sizes[mark, 1] = count[1], count[2]
            mark += 1
        if stop_tags:
            if count[1] == 0 and count[2] == 0:
                ended = LOST
                break
            if count[1] == n:
                ended = FIXED_1
                break
            if count[2] == n:
                ended = FIXED_2
                break
        if imm_every > 0 and t % imm_every == 0 and t < steps:
            j = np.random.randint(n)
            count[tag[j]] -= 1
            if arrived % 2 == 0:
                fuel[j], tag[j] = 0.0, 1
            else:
                fuel[j], tag[j] = 0.5 * fuel[j], 2
            count[tag[j]] += 1
            arrived += 1
    for j in range(mark, len(marks)):
        sizes[j, 0], sizes[j, 1] = count[1], count[2]
    return n, t, ended
