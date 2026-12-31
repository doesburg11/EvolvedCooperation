"""The camp fire world of camp_fire_hunting_range with the limit on joining a camp as a setting of its own.

In the screen's world a camp has `places` places (14): a newborn starts in its mother's camp only if that has a free
place, and a predator can move to a warmer camp only if that has a free place. One number sets both. Here the second
use is a setting of its own, `join`: a predator can move to a camp only while that camp has fewer than `join` members.
Newborns still go by `places`. With join == places the world is that of camp_fire_hunting_range, and the first
len(FIELDS) columns of the rows equal its rows exactly (test).

With join above places a camp can grow beyond `places` by newcomers. A newborn of such a camp finds it full and starts
in a camp with room near by, by the screen's rule for full camps.

Nothing else differs in what happens. The loop below is that of camp_fire_hunting_range/world.py, line for line, but
for the test of a free place where a predator moves, and for counting. Counting adds six columns (EXTRA) and draws no
random number:
  moves        moves to another camp per predator-step, since the last row;
  turned_away  looks at a warmer camp that took no newcomer, per predator-step, since the last row;
  warmer       now: of the other camps a predator could look at, the share where it would be warmer than at home;
  open_warmer  now: of those same camps, the share where it would be warmer and that it could join;
  closed       now: the share of camps that take no newcomer (`join` members or more);
  largest      the most members any camp had at any moment since the last row (or since the start).
`warmer` and `open_warmer` are averages over predators, each over all camps within `look` of its own but its own: what a
predator would find if it looked, whether or not anybody looks.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, FIELDS, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)

EXTRA = ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest")
COLUMNS = FIELDS + EXTRA


@njit(cache=True)
def _doors(n, camp, fuel, heat, size, join, look, fire, out):
    """What a predator would find if it looked now. out[0]: of the other camps within `look`, the share where it
    would be warmer than at home; out[1]: the share where it would be warmer and the camp has fewer than `join`
    members. Averages over the n predators; the rule for warmer is the one a predator moves by."""
    top = SAVE * UPKEEP
    warmer, can_join, seen = 0, 0, 0
    for i in range(n):
        h = heat[camp[i]] if fire == OWN else heat[camp[i]] + G0 * fuel[i]
        for dx in range(-look, look + 1):
            for dy in range(-look, look + 1):
                to = ((camp[i] // SIDE + dx) % SIDE) * SIDE + (camp[i] % SIDE + dy) % SIDE
                if to == camp[i]:
                    continue
                seen += 1
                if min(top, heat[to] + G0 * fuel[i]) > min(top, h):
                    warmer += 1
                    if size[to] < join:
                        can_join += 1
    out[0], out[1] = warmer / max(1, seen), can_join / max(1, seen)


@njit(cache=True)
def simulate(seed, k, hunt, look, places, join, fire, birth, start_fuel, mixed, evolve, follow, steps, every):
    """Returns one row of COLUMNS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
    hunt: a predator hunts on a random ground within `hunt` camps of its own (0: its own ground only).
    look: a predator that looks for a warmer camp sees a random camp within `look` camps of its own.
    places: a newborn starts in a camp only while that has fewer than `places` members.
    join: a predator moves to a camp only while that has fewer than `join` members.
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
    rows = np.full((steps // every, len(COLUMNS)), np.nan)
    births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, 7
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
                peak = max(peak, size[camp[n]])
                fuel[n] = _mutate(fuel[i]) if evolve else fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                n += 1
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                to = _near(camp[i], look)
                if min(top, heat[to] + G0 * fuel[i]) > min(top, h) and to != camp[i]:
                    if size[to] < join:                  # the one test that differs: there size[to] < places
                        size[camp[i]] -= 1
                        size[to] += 1
                        camp[i] = to
                        moved += 1
                        peak = max(peak, size[to])
                    else:
                        refused += 1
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
                row[14], row[15] = moved / eaters, refused / eaters
                _doors(n, camp, fuel, heat, size, join, look, fire, row[16:18])
                row[18], row[19] = (size >= join).sum() / CAMPS, peak
                births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, size.max()
            for i in range(n):
                anc[i] = i
    return rows
