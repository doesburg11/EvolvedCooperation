"""The camp fire world of camp_fire_fixed_following with one setting more: how often fuel mutates, and from when.

Nothing else in the world differs. The loop below is that of camp_fire_fixed_following/world.py, line for line, but
for the lines at a birth that draw the newborn's fuel. There the chance of a fuel mutation is MUTATION (0.01, as in
every earlier camp fire world) up to step `switch`, and MUTATION times `factor` after it; what a mutation does is
unchanged (half a new value drawn evenly between 0 and 1, half a step of 0.1 up or down, kept between 0 and 1).
The draws are made in the same order as before: one number decides whether fuel mutates, and only if it does, two
more decide how. So with `factor` 1 a run has exactly the rows, the sums, the sums per class of camp and the
faults of camp_fire_fixed_following for the same settings and seed, whatever `switch` is (test); and with another
`factor` a run is that run up to step `switch` and differs from it only from the first birth after that step at
which one of the two chances draws a mutation and the other does not.

The trait for following keeps its chance of MUTATION wherever it can mutate (in no arm of this module).

Counting adds `mutated`: per phase (the steps up to `switch`, the steps after it) the births at which fuel could
mutate, and the mutations drawn. A mutation drawn need not change the value: a step down from 0 or up from 1 leaves
it where it was.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_fixed_following.world import (ARRIVALS, BIRTHS, BORN_OUTSIDER, CAMP_SUMS, CLASSES,
                                                                DEATHS, FIRE, FOOD, GUEST, HEIR, HUNT, HUNTERS,
                                                                MEASURES, MEMBERS, MOVE, OUTSIDER, SAVED, SUMS,
                                                                _add_step)
from ecological_models.camp_fire_food_at_home.world import (COMMON, HERE, RARE, SELF, STATES, _ground_after_move,
                                                            _ground_at_birth)
from ecological_models.camp_fire_random_moves.world import COLUMNS, _doors
from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, G0, LEAVE, LOOK, MUTATION,
                                                      OWN, PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE,
                                                      SIDE, SPACE, UPKEEP, _measure, _mutate, _near)
from ecological_models.camp_fire_warmth_at_home.world import _warmth

__all__ = ["CAMP_SUMS", "CLASSES", "COLUMNS", "HERE", "MEASURES", "SELF", "STATES", "SUMS", "simulate"]


@njit(cache=True)
def _mutate_at(v, chance):
    """_mutate of camp_fire_screen with the chance as a setting: the same draws in the same order. Returns the
    value and whether a mutation was drawn."""
    if np.random.random() >= chance:
        return v, False
    if np.random.random() < 0.5:
        return np.random.random(), True
    return min(1.0, max(0.0, v + (0.1 if np.random.random() < 0.5 else -0.1))), True


@njit(cache=True)
def simulate(seed, k, hunt, look, places, join, wander, shuffle, fire, birth, start_fuel, mixed, evolve, follow,
             home, hearth_rule, start_move, steps, every, switch, factor):
    """Returns what camp_fire_fixed_following returns (the rows, the sums per state, the sums per state and class of
    camp, and `faults`), and `mutated`: for the steps up to `switch` and for the steps after it, the births at which
    fuel could mutate and the fuel mutations drawn at them (2 x 2, whole numbers). The settings are those of
    camp_fire_fixed_following, and two more: up to step `switch` a newborn's fuel mutates with chance MUTATION,
    after it with chance MUTATION times `factor`."""
    np.random.seed(seed)
    later = MUTATION * factor
    mutated = np.zeros((2, 2))                           # counting, new: births and fuel mutations per phase
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, move = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    ground, roamed = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)      # the hunting ground; who ever moved
    hearth = np.zeros(SPACE, np.int64)                   # the camp whose fire warms it
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = 0.0 if mixed and (i // CAMPS) % 2 == 1 else start_fuel
        ground[i] = camp[i]
        hearth[i] = camp[i]
        move[i] = start_move
    prey = np.full(CAMPS, 0.6 * PREY_MAX)
    heat = np.zeros(CAMPS)
    order, size = np.arange(SPACE), np.full(CAMPS, 7)
    crowd = np.full(CAMPS, 7)                            # counting: the predators whose ground is this one
    rows = np.full((steps // every, len(COLUMNS)), np.nan)
    births, warmth, eaters, moved, refused, peak = 0, 0.0, 0, 0, 0, 7
    away, brought, gained = 0, 0.0, 0.0
    top = SAVE * UPKEEP
    warm = np.zeros(CAMPS, np.int64)                     # counting: the class of each camp in this step,
    net, net_before = np.zeros(CAMPS), np.zeros(CAMPS)   # who came less who left, this step and the step before,
    fresh = np.zeros(SPACE, np.bool_)                    # who moved to its camp in the step before,
    now = np.zeros(3 + 2 * len(MEASURES))                # and the sums of this step
    sums = np.zeros((len(STATES), len(SUMS)))
    camp_sums = np.zeros((len(STATES), len(CLASSES), len(CAMP_SUMS)))
    again, again_crowd, faults = np.zeros(CAMPS, np.int64), np.zeros(CAMPS, np.int64), 0
    for t in range(1, steps + 1):
        for g in range(CAMPS):
            prey[g] += PREY_GROWTH * prey[g] * (1 - prey[g] / PREY_MAX) + 0.001
        heat[:] = 0.0
        for i in range(n):
            if fuel[i] > 0:
                heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
        everybody = 0.0                                  # counting: the state of this step and the class of each camp
        for i in range(n):
            everybody += fuel[i]
        state = 0 if everybody / n <= RARE else (2 if everybody / n >= COMMON else 1)
        mean_saved = 0.0
        for c in range(CAMPS):
            mean_saved += size[c] * min(top, heat[c])
        mean_saved /= n
        for c in range(CAMPS):
            warm[c] = 1 if min(top, heat[c]) > mean_saved + 1e-12 else 0
            camp_sums[state, warm[c], 10] += 1
            camp_sums[state, warm[c], 11] += size[c]
            camp_sums[state, warm[c], 12] += prey[c]
        now[:] = 0.0
        net[:] = 0.0
        now_n = n
        for i in range(now_n):
            order[i] = i
        for i in range(now_n - 1, 0, -1):
            j = np.random.randint(i + 1)
            order[i], order[j] = order[j], order[i]
        for q in range(now_n):
            i = order[q]
            alive[i] = True
            h = heat[camp[i]] if fire == OWN else heat[camp[i]] + G0 * fuel[i]
            outsider = hearth[i] != camp[i]
            saved = _warmth(top, h, G0 * fuel[i], outsider)            # by the fire, or by its own fuel
            blaze = min(top, h)                                        # counting: what the fire would save it
            warmth += saved
            eaters += 1
            energy[i] -= UPKEEP - saved + k * fuel[i]
            g = _near(ground[i], hunt)                   # around its ground, not around its camp
            expected = PREY_ENERGY * CATCH * prey[g] if prey[g] >= 1 else 0.0          # counting
            caught = 0.0
            if prey[g] >= 1 and np.random.random() < CATCH * prey[g]:
                prey[g] -= 1
                energy[i] += PREY_ENERGY
                caught = PREY_ENERGY
            mine = camp_sums[state, warm[camp[i]]]       # counting: this predator-step
            arrived = net_before[camp[i]] - (1.0 if fresh[i] else 0.0)
            fresh[i] = False
            guest = 1.0 if ground[i] != camp[i] else 0.0
            heir = 1.0 if ground[i] != camp[i] and not roamed[i] else 0.0
            out = 1.0 if outsider else 0.0
            born_out = 1.0 if outsider and not roamed[i] else 0.0
            now[0] += 1
            now[1] += fuel[i]
            now[2] += fuel[i] * fuel[i]
            now[FOOD] += caught
            now[FOOD + 1] += fuel[i] * caught
            now[HUNT] += expected
            now[HUNT + 1] += fuel[i] * expected
            now[SAVED] += saved
            now[SAVED + 1] += fuel[i] * saved
            now[MEMBERS] += size[camp[i]]
            now[MEMBERS + 1] += fuel[i] * size[camp[i]]
            now[ARRIVALS] += arrived
            now[ARRIVALS + 1] += fuel[i] * arrived
            now[HUNTERS] += crowd[ground[i]]
            now[HUNTERS + 1] += fuel[i] * crowd[ground[i]]
            now[GUEST] += guest
            now[GUEST + 1] += fuel[i] * guest
            now[HEIR] += heir
            now[HEIR + 1] += fuel[i] * heir
            now[FIRE] += blaze
            now[FIRE + 1] += fuel[i] * blaze
            now[OUTSIDER] += out
            now[OUTSIDER + 1] += fuel[i] * out
            now[BORN_OUTSIDER] += born_out
            now[BORN_OUTSIDER + 1] += fuel[i] * born_out
            now[MOVE] += move[i]                                       # counting, new: the trait for following
            now[MOVE + 1] += fuel[i] * move[i]
            mine[0] += 1
            mine[1] += fuel[i]
            mine[2] += caught
            mine[3] += expected
            mine[4] += saved
            mine[5] += size[camp[i]]
            mine[13] += crowd[ground[i]]
            mine[14] += guest
            mine[15] += heir
            mine[16] += blaze
            mine[17] += out
            mine[18] += born_out
            if energy[i] <= 0:
                alive[i] = False
                size[camp[i]] -= 1
                crowd[ground[i]] -= 1                    # counting
                now[DEATHS] += 1
                now[DEATHS + 1] += fuel[i]
                mine[7] += 1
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
                if evolve:                               # new: the chance is a setting, the draws are counted
                    phase = 0 if t <= switch else 1
                    value, happened = _mutate_at(fuel[i], MUTATION if phase == 0 else later)
                    fuel[n] = value
                    mutated[phase, 0] += 1
                    if happened:
                        mutated[phase, 1] += 1
                else:
                    fuel[n] = fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                ground[n] = _ground_at_birth(home, ground[i], camp[i], camp[n])
                hearth[n] = _ground_at_birth(hearth_rule, hearth[i], camp[i], camp[n])
                roamed[n] = False
                crowd[ground[n]] += 1                    # counting
                fresh[n] = False
                now[BIRTHS] += 1
                now[BIRTHS + 1] += fuel[i]
                mine[6] += 1
                n += 1
            to = -1                                      # the camp this predator moves to, if any
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                seen = _near(camp[i], look)
                if min(top, heat[seen] + G0 * fuel[i]) > min(top, h) and seen != camp[i]:     # by the fires, as before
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
                sums[state, len(SUMS) - 1] += 1          # counting: the move, and what it does to the two camps
                mine[8] += 1
                camp_sums[state, warm[to], 9] += 1
                net[camp[i]] -= 1
                net[to] += 1
                fresh[i] = True
                brought += fuel[i]
                gained += min(top, heat[to] + G0 * fuel[i]) - min(top, h)      # between the two fires, as before
                size[camp[i]] -= 1
                size[to] += 1
                camp[i] = to
                moved += 1
                peak = max(peak, size[to])
                roamed[i] = True
                crowd[ground[i]] -= 1                    # the hunt goes along, or stays where it was
                ground[i] = _ground_after_move(home, ground[i], to)
                crowd[ground[i]] += 1
                hearth[i] = _ground_after_move(hearth_rule, hearth[i], to)     # so does the hearth
        _add_step(sums[state], now)                      # counting: this step, and the moves for the next one
        net_before[:] = net
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m] = camp[i], energy[i], fuel[i], move[i], anc[i]
                ground[m], roamed[m], hearth[m] = ground[i], roamed[i], hearth[i]
                fresh[m] = fresh[i]                      # counting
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
                again[:] = 0                             # counting: does it still add up?
                again_crowd[:] = 0
                for i in range(n):
                    again[camp[i]] += 1
                    again_crowd[ground[i]] += 1
                    if home == HERE and ground[i] != camp[i]:
                        faults += 1
                    if hearth_rule == HERE and hearth[i] != camp[i]:
                        faults += 1
                    if home == hearth_rule and ground[i] != hearth[i]:
                        faults += 1
                for c in range(CAMPS):
                    if again[c] != size[c]:
                        faults += 1
                    if again_crowd[c] != crowd[c]:
                        faults += 1
            for i in range(n):
                anc[i] = i
    return rows, sums, camp_sums, faults, mutated
