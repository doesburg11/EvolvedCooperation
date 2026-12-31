"""The camp fire world of camp_fire_join_limit with two more ways of moving between camps.

In the screen's world a predator with the trait `move` looks, now and then, at one camp near its own and moves there
if it would be warmer there and the camp takes a newcomer. Two things come together in that rule: who leaves (a
predator that has seen a warmer camp) and where it lands (in that warmer camp). Two settings take them apart:

  wander   a chance per predator-step. With that chance a predator, whatever its `move`, draws one camp near its own
           and moves there if the camp takes a newcomer, warmer or not. Who leaves and where it lands are both random.
  shuffle  True: a predator that looks and finds a warmer camp that takes a newcomer does not move there. It draws a
           second camp near its own and moves there if that camp takes a newcomer, warmer or not; else it stays. Who
           leaves is as in the screen's rule; where it lands is random.

With wander == 0 and shuffle == False the world is that of camp_fire_join_limit, and its first 20 columns equal that
world's rows exactly (test); with join == places besides, the first len(FIELDS) columns equal the rows of
camp_fire_hunting_range. The loop below is that of camp_fire_join_limit/world.py, line for line, but for these two
settings and for counting. A random number is drawn for them only where a setting is on: one per predator-step where
wander > 0 (and one more for the camp when the chance comes up), one per warmer camp found where shuffle is True.

Counting adds nine columns (EXTRA) and draws no random number:
  moves        moves to another camp per predator-step, since the last row (of every kind);
  turned_away  tries to move that found the camp closed, per predator-step, since the last row: looks at a warmer
               camp that took no newcomer, and random draws of a camp that took none;
  warmer       now: of the other camps a predator could look at, the share where it would be warmer than at home;
  open_warmer  now: of those same camps, the share where it would be warmer and that it could join;
  closed       now: the share of camps that take no newcomer (`join` members or more);
  largest      the most members any camp had at any moment since the last row (or since the start);
  mover_fuel   the mean fuel trait of the predators that moved, since the last row (no value if nobody moved);
  gain         the mean warmth a move gained: warmth in the new camp less warmth at home, both as the rule for moving
               reckons them, as a share of the ceiling, since the last row (no value if nobody moved);
  born_away    newborns that started in another camp than their mother's, per predator-step, since the last row.
`warmer` and `open_warmer` are averages over predators, each over all camps within `look` of its own but its own: what a
predator would find if it looked, whether or not anybody looks.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, FIELDS, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)

EXTRA = ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest", "mover_fuel", "gain", "born_away")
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
def simulate(seed, k, hunt, look, places, join, wander, shuffle, fire, birth, start_fuel, mixed, evolve, follow,
             steps, every):
    """Returns one row of COLUMNS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
    hunt: a predator hunts on a random ground within `hunt` camps of its own (0: its own ground only).
    look: a predator that looks for a camp sees a random camp within `look` camps of its own.
    places: a newborn starts in a camp only while that has fewer than `places` members.
    join: a predator moves to a camp only while that has fewer than `join` members.
    wander: the chance per predator-step of a try to move to a random camp within `look`.
    shuffle: True sends a predator that found a warmer camp to a random camp within `look` instead.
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
    away, brought, gained = 0, 0.0, 0.0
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
                if camp[n] != camp[i]:
                    away += 1
                fuel[n] = _mutate(fuel[i]) if evolve else fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                n += 1
            to = -1                                      # the camp this predator moves to, if any
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                seen = _near(camp[i], look)
                if min(top, heat[seen] + G0 * fuel[i]) > min(top, h) and seen != camp[i]:
                    if size[seen] >= join:
                        refused += 1
                    elif not shuffle:
                        to = seen
                    else:                                # leaves as for warmth, lands at random
                        drawn = _near(camp[i], look)
                        if drawn != camp[i]:
                            if size[drawn] < join:
                                to = drawn
                            else:
                                refused += 1
            if wander > 0.0 and np.random.random() < wander:
                drawn = _near(camp[i], look)
                if drawn != camp[i] and to < 0:
                    if size[drawn] < join:
                        to = drawn
                    else:
                        refused += 1
            if to >= 0:
                brought += fuel[i]
                gained += min(top, heat[to] + G0 * fuel[i]) - min(top, h)
                size[camp[i]] -= 1
                size[to] += 1
                camp[i] = to
                moved += 1
                peak = max(peak, size[to])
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
                if moved > 0:
                    row[20], row[21] = brought / moved, gained / moved / top
                row[22] = away / eaters
                births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, size.max()
                away, brought, gained = 0, 0.0, 0.0
            for i in range(n):
                anc[i] = i
    return rows
