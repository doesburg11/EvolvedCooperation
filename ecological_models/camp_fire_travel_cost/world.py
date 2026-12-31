"""The camp fire world of camp_fire_join_limit with a price on moving to a warmer camp.

In the screen's world a predator with the trait `move` looks, now and then, at one camp near its own and moves there
if it would be warmer there and the camp takes a newcomer. The move is free. Two settings are added here:

  cost     energy that a move to a warmer camp costs the mover, the same for every move. A predator moves only if it
           has more energy than the move costs, and then pays it. Newborns are placed as before, free of charge.
  choosy   True: every predator has a second evolving trait `pick` between 0 and 1. It moves to a camp it looks at
           only if it would gain more warmth there than `pick` times the ceiling. `pick` is `pick0` for everybody
           at the start (0: any gain will do, the screen's rule) and mutates at birth as fuel and `move` do. False:
           `pick` stays what it was at the start.

With cost == 0, choosy == False and pick0 == 0 the world is that of camp_fire_join_limit, and its first 20 columns
equal that world's rows exactly (test); its first 23 equal those of camp_fire_random_moves with both of that world's
settings off. The loop below is that of camp_fire_join_limit/world.py, line for line, but for these settings and for
counting. A random number is drawn for them only where choosy is True: the mutation of `pick` at a birth.

Counting adds eleven columns (EXTRA) and draws no random number:
  moves        moves to another camp per predator-step, since the last row;
  turned_away  looks at a camp that was warm enough for the looker and took no newcomer, per predator-step, since the
               last row;
  warmer       now: of the other camps a predator could look at, the share where it would be warmer than at home;
  open_warmer  now: of those same camps, the share where it would be warmer and that it could join;
  closed       now: the share of camps that take no newcomer (`join` members or more);
  largest      the most members any camp had at any moment since the last row (or since the start);
  mover_fuel   the mean fuel trait of the predators that moved, since the last row (no value if nobody moved);
  gain         the mean warmth a move gained: warmth in the new camp less warmth at home, both as the rule for moving
               reckons them, as a share of the ceiling, since the last row (no value if nobody moved);
  born_away    newborns that started in another camp than their mother's, per predator-step, since the last row;
  poor         looks at a camp that was warm enough and had room, by a predator that could not pay for the move, per
               predator-step, since the last row;
  pick         now: the mean of the trait `pick`.
`warmer` and `open_warmer` are averages over predators, each over all camps within `look` of its own but its own: what a
predator would find if it looked and took any gain, whether or not anybody looks and whatever its `pick`.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, FIELDS, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)

EXTRA = ("moves", "turned_away", "warmer", "open_warmer", "closed", "largest", "mover_fuel", "gain", "born_away",
         "poor", "pick")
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
def simulate(seed, k, hunt, look, places, join, cost, choosy, pick0, fire, birth, start_fuel, mixed, evolve, follow,
             steps, every):
    """Returns one row of COLUMNS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
    hunt: a predator hunts on a random ground within `hunt` camps of its own (0: its own ground only).
    look: a predator that looks for a camp sees a random camp within `look` camps of its own.
    places: a newborn starts in a camp only while that has fewer than `places` members.
    join: a predator moves to a camp only while that has fewer than `join` members.
    cost: the energy a move to a warmer camp costs; a predator moves only if it has more energy than that.
    choosy: True lets the trait `pick` mutate (a move needs a gain in warmth above `pick` times the ceiling).
    pick0: the `pick` of everybody at the start (0 in every registered run; other values serve the tests).
    mixed: 3 of the 7 founders of every camp never help (to follow two fixed types with evolve = False).
    follow: False keeps `move` at 0, so nobody follows warm camps."""
    np.random.seed(seed)
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, move, pick = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = 0.0 if mixed and (i // CAMPS) % 2 == 1 else start_fuel
        pick[i] = pick0
    prey = np.full(CAMPS, 0.6 * PREY_MAX)
    heat = np.zeros(CAMPS)
    order, size = np.arange(SPACE), np.full(CAMPS, 7)
    rows = np.full((steps // every, len(COLUMNS)), np.nan)
    births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, 7
    away, brought, gained, poor = 0, 0.0, 0.0, 0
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
                pick[n] = _mutate(pick[i]) if evolve and follow and choosy else pick[i]
                births += 1
                n += 1
            to = -1                                      # the camp this predator moves to, if any
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                seen = _near(camp[i], look)
                if min(top, heat[seen] + G0 * fuel[i]) > min(top, h) + pick[i] * top and seen != camp[i]:
                    if size[seen] >= join:
                        refused += 1
                    elif energy[i] <= cost:              # cannot pay for the move
                        poor += 1
                    else:
                        to = seen
            if to >= 0:
                energy[i] -= cost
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
                pick[m] = pick[i]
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
                row[22], row[23], row[24] = away / eaters, poor / eaters, pick[:n].mean()
                births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, size.max()
                away, brought, gained, poor = 0, 0.0, 0.0, 0
            for i in range(n):
                anc[i] = i
    return rows
