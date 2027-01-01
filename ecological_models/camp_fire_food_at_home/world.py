"""The camp fire world of camp_fire_crowding_check with one new rule: a predator that moves can keep its hunting ground.

In every camp fire world so far a predator hunts around the camp it is in. One that moves to another camp hunts there
from its next turn on, and so takes food from the members it joined. Here every predator has a ground of its own: the
camp on whose ground it hunts (with a hunting range: the camp around which it hunts). The setting `home` says what
becomes of it:

  HERE  as before: the ground is the camp the predator is in. A move takes the hunt along.
  SELF  a predator keeps, for life, the ground of the camp it started in (a founder: its first camp; a newborn: the
        camp it starts in, whoever its mother is). A move changes where it warms itself, where its fuel burns, which
        place it takes and where its children start. It does not change where it hunts.
  LINE  as SELF, and a child that starts in the camp of its mother takes its mother's ground. So the offspring that a
        newcomer has in the camp it joined hunt where she hunts, and theirs after them, as long as each starts in its
        mother's camp. A child that starts in another camp (one in ten by the rule for newborns, and every child that
        finds its mother's camp full) takes the ground of that camp, as under SELF.

Nothing else differs. The loop below is that of camp_fire_crowding_check/world.py, line for line, but for this rule
and for counting. The rule draws no random number. With home == HERE a run has exactly the rows and the sums of that
world for the same settings and seed (test), and with no moves the three settings give the same run (test).

A predator is a guest while its ground is not the camp it is in. Counting adds three measures per predator-step to
the seven of camp_fire_crowding_check (food, hunt, saved, members, births, deaths, arrivals; see there):
  hunters   the predators whose ground is this predator's ground, at the start of its turn, itself included. With
            hunting on the own ground (hunt == 0) they are the ones that hunt the same prey. Under HERE they are the
            members of its camp;
  guest     1 if it is a guest at the start of its turn, else 0;
  heir      1 if it is a guest that never moved itself: it got a ground away from its camp at birth (under LINE
            only), else 0.
Slopes on own fuel are reckoned within a step, as there: per step the world adds n times the variance of fuel
(`spread`) and n times the covariance of fuel with each measure (`with_<measure>`). The sums are kept per state of
the world (helping rare, between, common, by the mean fuel at the start of the step) and, in a second tally of plain
sums, per state and class of camp (colder, warmer, by the warmth of the predator's camp at the start of the step).

A check on the counting itself: at every row the members of each camp and the hunters of each ground are counted
again from the predators that are there, and under HERE every predator's ground must be its camp. `faults` is the
number of camps, grounds and predators for which that went wrong, over the whole run: it must be 0.

SUMS names the sums of the first tally (per state), CAMP_SUMS those of the second (per state and class).
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_random_moves.world import COLUMNS, _doors
from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, G0, LEAVE, LOOK, OWN,
                                                      PREY_ENERGY, PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE,
                                                      SPACE, UPKEEP, _measure, _mutate, _near)

HERE, SELF, LINE = 0, 1, 2                 # what becomes of a predator's hunting ground (see above)
RARE, COMMON = 0.15, 0.25                  # the screen's bars: helping lost at most 0.15, kept at least 0.25
STATES = ("rare", "between", "common")
CLASSES = ("colder", "warmer")
MEASURES = ("food", "hunt", "saved", "members", "births", "deaths", "arrivals", "hunters", "guest", "heir")
SUMS = ("steps", "fuel", "fuel2", "spread", *(name for y in MEASURES for name in (y, "with_" + y)), "moves")
CAMP_SUMS = ("steps", "fuel", "food", "hunt", "saved", "members", "births", "deaths", "left", "came", "camps",
             "camp_members", "camp_prey", "hunters", "guest", "heir")
(FOOD, HUNT, SAVED, MEMBERS, BIRTHS, DEATHS, ARRIVALS, HUNTERS, GUEST,
 HEIR) = (3 + 2 * j for j in range(10))    # where a measure sits in `now`


@njit(cache=True)
def _ground_at_birth(home, mother_ground, mother_camp, camp):
    """The ground of a newborn that starts in `camp`."""
    return mother_ground if home == LINE and camp == mother_camp else camp


@njit(cache=True)
def _ground_after_move(home, ground, to):
    """The ground of a predator that moves to the camp `to`."""
    return to if home == HERE else ground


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
             home, steps, every):
    """Returns the rows of camp_fire_random_moves (one row of COLUMNS per `every` steps, a multiple of DEPTH), the
    sums per state (len(STATES) x len(SUMS)), the sums per state and class of camp (len(STATES) x len(CLASSES) x
    len(CAMP_SUMS)), both over all steps that were run, and `faults` (see above; 0 if the counting adds up). The
    settings are those of camp_fire_random_moves, and `home`: HERE, SELF or LINE."""
    np.random.seed(seed)
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, move = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    ground, roamed = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)      # the new rule; who ever moved itself
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = 0.0 if mixed and (i // CAMPS) % 2 == 1 else start_fuel
        ground[i] = camp[i]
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
            saved = min(top, h)
            warmth += saved
            eaters += 1
            energy[i] -= UPKEEP - saved + k * fuel[i]
            g = _near(ground[i], hunt)                   # the new rule: around its ground, not around its camp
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
            mine[0] += 1
            mine[1] += fuel[i]
            mine[2] += caught
            mine[3] += expected
            mine[4] += saved
            mine[5] += size[camp[i]]
            mine[13] += crowd[ground[i]]
            mine[14] += guest
            mine[15] += heir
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
                fuel[n] = _mutate(fuel[i]) if evolve else fuel[i]
                move[n] = _mutate(move[i]) if evolve and follow else move[i]
                births += 1
                ground[n] = _ground_at_birth(home, ground[i], camp[i], camp[n])        # the new rule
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
                roamed[i] = True
                crowd[ground[i]] -= 1                    # the new rule: the hunt goes along, or stays where it was
                ground[i] = _ground_after_move(home, ground[i], to)
                crowd[ground[i]] += 1
        _add_step(sums[state], now)                      # counting: this step, and the moves for the next one
        net_before[:] = net
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m] = camp[i], energy[i], fuel[i], move[i], anc[i]
                ground[m], roamed[m] = ground[i], roamed[i]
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
                for c in range(CAMPS):
                    if again[c] != size[c]:
                        faults += 1
                    if again_crowd[c] != crowd[c]:
                        faults += 1
            for i in range(n):
                anc[i] = i
    return rows, sums, camp_sums, faults
