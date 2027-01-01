"""The camp fire world of camp_fire_random_moves with more counting, and no new rule.

The loop below is that of camp_fire_random_moves/world.py, line for line, but for counting: a run of this world has
exactly the rows of that world for the same settings and seed (test). Nothing that is counted here draws a random
number or changes what a predator does.

What is counted. Every predator that is there at the start of a step takes one turn in it: one predator-step. For
each predator-step the world notes the predator's fuel trait and seven measures:
  food      the energy of the prey it caught in that turn (PREY_ENERGY or nothing);
  hunt      the energy it could expect from its hunt: the chance of a catch on the ground it drew, times PREY_ENERGY
            (the chance is CATCH times the prey there, at most 0.052 with at most 40 prey on a ground). Over many
            turns `food` and `hunt` have the same mean; `hunt` leaves out the luck of the catch;
  saved     the upkeep that the fire saved it in that turn (energy);
  members   the members of its camp at the start of its turn, itself included;
  births, deaths   whether it gave birth, and whether it starved, in that turn;
  arrivals  the predators that moved into its camp during the step before, less those that moved out of that camp
            during the step before, itself not counted (a predator that itself moved in during the step before does
            not count its own arrival). The camp is the one it is in at the start of its turn.

Slopes on own fuel are reckoned within a step: only predators that take a turn in the same step are compared. For
every step, with n predators taking a turn, the world adds to the sums
  spread   = sum(fuel^2) - sum(fuel)^2 / n                       (n times the variance of fuel in that step)
  with_y   = sum(fuel * y) - sum(fuel) * sum(y) / n              (n times the covariance of fuel and y in that step)
for each of the seven measures y, next to the plain sums of fuel, fuel^2 and y. The slope of y on own fuel over any
set of steps is then sum(with_y) / sum(spread): a least-squares slope with a level of its own for every step.

The sums are kept apart for three states of the world and, in a second tally of plain sums, also for two classes of
camp:
  state   by the mean fuel of all predators at the start of the step: `rare` (at most RARE), `common` (at least
          COMMON), else `between`. RARE and COMMON are the screen's bars for helping lost and helping kept.
  class   by the warmth of a camp's fire at the start of the step, min(ceiling, heat of the camp): `warmer` if that
          is more than 1e-12 above its mean over all predators at that moment (the margin is against rounding), else
          `colder`. A predator-step counts for the class of the predator's camp at the start of its turn. A move
          counts as `left` for the class of the old camp and as `came` for the class of the new one. Every step,
          every camp also adds 1 to `camps` of its class, its members at the start of the step to `camp_members`
          and the prey on its own ground (after regrowth) to `camp_prey`.

SUMS names the sums of the first tally (per state), CAMP_SUMS those of the second (per state and class).
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_random_moves.world import COLUMNS, _doors
from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)

RARE, COMMON = 0.15, 0.25                  # the screen's bars: helping lost at most 0.15, kept at least 0.25
STATES = ("rare", "between", "common")
CLASSES = ("colder", "warmer")
MEASURES = ("food", "hunt", "saved", "members", "births", "deaths", "arrivals")
SUMS = ("steps", "fuel", "fuel2", "spread", *(name for y in MEASURES for name in (y, "with_" + y)), "moves")
CAMP_SUMS = ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths", "left", "came", "camps",
             "camp_members", "camp_prey")
FOOD, HUNT, SAVED, MEMBERS, BIRTHS, DEATHS, ARRIVALS = (3 + 2 * j for j in range(7))   # where a measure sits in `now`


@njit(cache=True)
def _add_step(tally, now):
    """Adds one step to the sums of its state. now: the predators that took a turn, the sums of their fuel and
    fuel^2, and for each measure y in the order of MEASURES the sums of y and of fuel * y, all over that step."""
    n = now[0]
    if n > 0:
        tally[0] += n
        tally[1] += now[1]
        tally[2] += now[2]
        tally[3] += now[2] - now[1] * now[1] / n
        for j in range(len(MEASURES)):
            tally[4 + 2 * j] += now[3 + 2 * j]
            tally[5 + 2 * j] += now[4 + 2 * j] - now[1] * now[3 + 2 * j] / n


@njit(cache=True)
def simulate(seed, k, hunt, look, places, join, wander, shuffle, fire, birth, start_fuel, mixed, evolve, follow,
             steps, every):
    """Returns the rows of camp_fire_random_moves (one row of COLUMNS per `every` steps, a multiple of DEPTH), the
    sums per state (len(STATES) x len(SUMS)) and the sums per state and class of camp (len(STATES) x len(CLASSES) x
    len(CAMP_SUMS)), both over all steps that were run. The settings are those of camp_fire_random_moves."""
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
    warm = np.zeros(CAMPS, np.int64)                     # counting: the class of each camp in this step,
    net, net_before = np.zeros(CAMPS), np.zeros(CAMPS)   # who came less who left, this step and the step before,
    fresh = np.zeros(SPACE, np.bool_)                    # who moved to its camp in the step before,
    now = np.zeros(3 + 2 * len(MEASURES))                # and the sums of this step
    sums = np.zeros((len(STATES), len(SUMS)))
    camp_sums = np.zeros((len(STATES), len(CLASSES), len(CAMP_SUMS)))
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
            saved = min(top, h)
            warmth += saved
            eaters += 1
            energy[i] -= UPKEEP - saved + k * fuel[i]
            g = _near(camp[i], hunt)
            expected = PREY_ENERGY * CATCH * prey[g] if prey[g] >= 1 else 0.0          # counting
            caught = 0.0
            if prey[g] >= 1 and np.random.random() < CATCH * prey[g]:
                prey[g] -= 1
                energy[i] += PREY_ENERGY
                caught = PREY_ENERGY
            mine = camp_sums[state, warm[camp[i]]]       # counting: this predator-step
            arrived = net_before[camp[i]] - (1.0 if fresh[i] else 0.0)
            fresh[i] = False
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
            mine[0] += 1
            mine[1] += fuel[i]
            mine[2] += caught
            mine[3] += expected
            mine[4] += saved
            mine[5] += size[camp[i]]
            if energy[i] <= 0:
                alive[i] = False
                size[camp[i]] -= 1
                now[DEATHS] += 1                         # counting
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
                fuel[n] = _mutate(fuel[i]) if evolve else fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                fresh[n] = False                         # counting
                now[BIRTHS] += 1
                now[BIRTHS + 1] += fuel[i]
                mine[6] += 1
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
                sums[state, len(SUMS) - 1] += 1          # counting: the move, and what it does to the two camps
                mine[8] += 1
                camp_sums[state, warm[to], 9] += 1
                net[camp[i]] -= 1
                net[to] += 1
                fresh[i] = True
                brought += fuel[i]
                gained += min(top, heat[to] + G0 * fuel[i]) - min(top, h)
                size[camp[i]] -= 1
                size[to] += 1
                camp[i] = to
                moved += 1
                peak = max(peak, size[to])
        _add_step(sums[state], now)                      # counting: this step, and the moves for the next one
        net_before[:] = net
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m] = camp[i], energy[i], fuel[i], move[i], anc[i]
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
            for i in range(n):
                anc[i] = i
    return rows, sums, camp_sums
