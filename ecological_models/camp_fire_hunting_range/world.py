"""The camp fire screen's world, with the hunting range and the looking range as two settings.

In `camp_fire_screen/world.py` one number, `hunt`, sets two things: how far from its camp a predator hunts, and how far
away it looks for a warmer camp. Here they are separate (`hunt` and `look`), so that the hunting range can change alone.
Nothing else differs: the constants and helpers are imported, not copied, and the loop below is the screen's, line for
line, but for the one call that picks the camp a predator looks at. With look == hunt the rows equal those of the
screen's `simulate` exactly (test).

hunt = 0: a predator hunts only on the ground of its own camp. The relatedness of competitors (r_c) is then that of
camp-mates (r), because only camp-mates hunt the same ground.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, FIELDS, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)


@njit(cache=True)
def simulate(seed, k, hunt, look, places, fire, birth, start_fuel, mixed, evolve, follow, steps, every):
    """Returns one row of FIELDS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
    hunt: a predator hunts on a random ground within `hunt` camps of its own (0: its own ground only).
    look: a predator that looks for a warmer camp sees a random camp within `look` camps of its own.
    mixed: 3 of the 7 founders of every camp never help (to follow two fixed types with evolve = False).
    follow: False keeps `move` at 0, so nobody follows warm camps."""
    np.random.seed(seed)
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, move = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = 0.0 if mixed and (i // CAMPS) % 2 == 1 else start_fuel
    prey = np.full(CAMPS, 0.6 * PREY_MAX)
    heat = np.zeros(CAMPS)
    order, size = np.arange(SPACE), np.full(CAMPS, 7)
    rows = np.full((steps // every, len(FIELDS)), np.nan)
    births, warmth, eaters = 0, 0.0, 0
    top = SAVE * UPKEEP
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
                continue
            if energy[i] >= BIRTH and n < SPACE and n < places * CAMPS:
                energy[i] -= CHILD
                energy[n], alive[n], anc[n] = CHILD, True, anc[i]
                if birth == RANDOM_CAMP:
                    camp[n] = np.random.randint(CAMPS)
                else:
                    camp[n] = _near(camp[i], 1) if np.random.random() < LEAVE else camp[i]
                reach = 1
                while size[camp[n]] >= places:           # full: look near by, then further away
                    camp[n] = np.random.randint(CAMPS) if birth == RANDOM_CAMP else _near(camp[i], min(reach, SIDE // 2))
                    reach += 1
                size[camp[n]] += 1
                fuel[n] = _mutate(fuel[i]) if evolve else fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                n += 1
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                to = _near(camp[i], look)                # the one line that differs from the screen's (there: hunt)
                if min(top, heat[to] + G0 * fuel[i]) > min(top, h) and to != camp[i] and size[to] < places:
                    size[camp[i]] -= 1
                    size[to] += 1
                    camp[i] = to
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m] = camp[i], energy[i], fuel[i], move[i], anc[i]
                m += 1
        n = m
        if n < 2:
            break
        if t % DEPTH == 0:
            if t % every == 0:
                heat[:] = 0.0
                for i in range(n):
                    heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
                row = rows[t // every - 1]
                _measure(n, camp, fuel, move, anc, heat, k, hunt, row)
                row[11], row[12] = warmth / eaters / top, births / eaters
                births, warmth, eaters = 0, 0.0, 0
            for i in range(n):
                anc[i] = i
    return rows
