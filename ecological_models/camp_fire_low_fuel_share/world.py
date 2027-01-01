"""The camp fire world of camp_fire_random_birth_cause with two fixed kinds of predators and a share set by hand.

The rules are those of camp_fire_random_birth_cause for one group of settings: hunting on the own ground, a newcomer
keeps hunting on the ground it started on, every predator follows warm camps at the highest rate (held fixed), and
fuel does not mutate. The counting of that module is left out, so the loop is shorter; for the same seed the
predators and their fuel are the same as there (test).

What is new: every founder draws its fuel from a range (the helpers' range), the world runs `settle` steps, and at
the end of step `settle` a drawn part of the predators alive is switched: each of them draws a new fuel from a
second, low range, or keeps its fuel and gets a label only (the neutral control). From then on there are two kinds.
A newborn has its mother's kind and exactly her fuel, and the share of the switched kind is followed.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_food_at_home.world import SELF, _ground_after_move, _ground_at_birth
from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, G0, LEAVE, LOOK, OWN, PREY_ENERGY,
                                                      PREY_GROWTH, PREY_MAX, RANDOM_CAMP, SAVE, SIDE, SPACE, UPKEEP,
                                                      _near)

COUNTS = ("predator-steps", "births", "deaths", "food", "warmth", "camp-mates", "moves", "left by a mate",
          "joined by a mate")                            # per kind, after the switch
LABEL = -1.0                                             # as the low range: the switched keep their fuel


@njit(cache=True)
def simulate(seed, k, look, places, fire, birth, high, low, mixed, settle, share, marks):
    """Returns `seen`, `counts` and `faults`. `seen`: the predators alive and those of the switched kind, right after
    the switch (first line) and at the end of the step `marks[m]` steps after it (one line each; -1 where the
    run stopped before: it stops when fewer than two predators are left). `counts`: per kind (not switched, switched) over the steps after the switch, the
    sums of COUNTS (food and warmth in energy; camp-mates at its turn; its own moves; the times a camp-mate left its
    camp, and a predator joined it, by a move). `faults`: camps whose members, or whose switched members, do not add up
    right after the switch or at a mark.
    The settings: the energy a fuel of 1 costs per step, how far a predator looks for a camp, the places of a camp,
    the fire and where newborns start; the lowest and highest fuel of the founders; the lowest and highest fuel of the
    switched kind (LABEL for both: they keep their fuel); `mixed`
    (for the tests: 3 of 7 founders have the lowest low fuel from the start and count as switched, as in the start from
    two kinds of camp_fire_screen); the steps before the switch; the share switched; the marks."""
    np.random.seed(seed)
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, kind = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE, np.int64)
    ground, size = np.zeros(SPACE, np.int64), np.full(CAMPS, 7)
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD)
        kind[i] = 1 if mixed and (i // CAMPS) % 2 == 1 else 0
        ground[i] = camp[i]
        fuel[i] = low[0] if kind[i] == 1 else high[0]
        if high[1] > high[0]:
            fuel[i] += np.random.random() * (high[1] - high[0])
    switched = np.zeros(CAMPS, np.int64)                 # the members of each camp that are of the switched kind
    if mixed:
        for i in range(n):
            switched[camp[i]] += kind[i]
    prey, heat, order = np.full(CAMPS, 0.6 * PREY_MAX), np.zeros(CAMPS), np.arange(SPACE)
    top = SAVE * UPKEEP
    seen = np.full((len(marks) + 1, 2), -1)
    counts, again, faults = np.zeros((2, len(COUNTS))), np.zeros((CAMPS, 2), np.int64), 0
    for t in range(1, settle + marks[-1] + 1):
        for g in range(CAMPS):
            prey[g] += PREY_GROWTH * prey[g] * (1 - prey[g] / PREY_MAX) + 0.001
        heat[:] = 0.0
        for i in range(n):
            if fuel[i] > 0:
                heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
        now_n = n
        for i in range(now_n):
            order[i] = i
        for i in range(now_n - 1, 0, -1):
            j = np.random.randint(i + 1)
            order[i], order[j] = order[j], order[i]
        for q in range(now_n):
            i = order[q]
            alive[i] = True
            own = fuel[i]
            h = heat[camp[i]] if fire == OWN else heat[camp[i]] + G0 * own
            saved = min(top, h)
            energy[i] -= UPKEEP - saved + k * own
            g = _near(ground[i], 0)                      # the own ground (the draws of the world it comes from)
            caught = 0.0
            if prey[g] >= 1 and np.random.random() < CATCH * prey[g]:
                prey[g] -= 1
                energy[i] += PREY_ENERGY
                caught = PREY_ENERGY
            if t > settle:
                counts[kind[i], 0] += 1
                counts[kind[i], 3] += caught
                counts[kind[i], 4] += saved
                counts[kind[i], 5] += size[camp[i]] - 1
            if energy[i] <= 0:
                alive[i] = False
                size[camp[i]] -= 1
                switched[camp[i]] -= kind[i]
                if t > settle:
                    counts[kind[i], 2] += 1
                continue
            if energy[i] >= BIRTH and n < SPACE and n < places * CAMPS:
                energy[i] -= CHILD
                energy[n], alive[n], kind[n], fuel[n] = CHILD, True, kind[i], own
                if birth == RANDOM_CAMP:
                    camp[n] = np.random.randint(CAMPS)
                else:
                    camp[n] = _near(camp[i], 1) if np.random.random() < LEAVE else camp[i]
                reach = 1
                while size[camp[n]] >= places:           # full: look near by, then further away
                    camp[n] = np.random.randint(CAMPS) if birth == RANDOM_CAMP else _near(camp[i], min(reach, SIDE // 2))
                    reach += 1
                size[camp[n]] += 1
                switched[camp[n]] += kind[n]
                ground[n] = _ground_at_birth(SELF, ground[i], camp[i], camp[n])
                if t > settle:
                    counts[kind[i], 1] += 1
                n += 1
            if np.random.random() < LOOK:
                np.random.random()                       # the draw for following: always yes at the highest rate
                to = _near(camp[i], look)
                if min(top, heat[to] + G0 * own) > min(top, h) and to != camp[i] and size[to] < places:
                    size[camp[i]] -= 1
                    switched[camp[i]] -= kind[i]
                    if t > settle:                       # counting: the move, for who stays and for who is there
                        counts[kind[i], 6] += 1
                        counts[0, 7] += size[camp[i]] - switched[camp[i]]
                        counts[1, 7] += switched[camp[i]]
                        counts[0, 8] += size[to] - switched[to]
                        counts[1, 8] += switched[to]
                    size[to] += 1
                    switched[to] += kind[i]
                    camp[i] = to
                    ground[i] = _ground_after_move(SELF, ground[i], to)
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], kind[m], ground[m], fuel[m] = camp[i], energy[i], kind[i], ground[i], fuel[i]
                m += 1
        n = m
        if n < 2:
            break
        if t == settle:                                  # the switch: a drawn part of everybody alive
            if not mixed:
                for i in range(n):
                    order[i] = i
                for i in range(int(round(share * n))):
                    j = i + np.random.randint(n - i)
                    order[i], order[j] = order[j], order[i]
                    kind[order[i]] = 1
                    switched[camp[order[i]]] += 1
                    if low[0] >= 0:
                        fuel[order[i]] = low[0] + np.random.random() * (low[1] - low[0])
        for m in range(len(marks) + 1):
            if t == settle + (marks[m - 1] if m > 0 else 0):
                seen[m, 0], seen[m, 1] = n, kind[:n].sum()
                again[:] = 0
                for i in range(n):
                    again[camp[i], 0] += 1
                    again[camp[i], 1] += kind[i]
                for c in range(CAMPS):
                    if again[c, 0] != size[c] or again[c, 1] != switched[c]:
                        faults += 1
    return seen, counts, faults
