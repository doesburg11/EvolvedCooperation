"""The camp fire world of camp_fire_random_birth_cause with a record of descent added. Nothing in the world differs.

The loop below is that of camp_fire_random_birth_cause/world.py, line for line (without its start from two kinds of
predators, which no arm here uses). What is added only watches: it draws no random number and changes no value of
the world, so a run has exactly the rows, the sums, the sums per class of camp, the faults and the counts of births
and fuel mutations of camp_fire_random_birth_cause for the same settings and seed (test).

What is recorded.

- **Fuel lines.** Fuel changes only at a birth at which it mutates. Every newborn whose fuel differs from its
  mother's starts a fuel line with a number of its own; every other newborn is of its mother's line. So all
  predators of one line bring the same fuel. The predators of the start are line 0. Per line: the step it started,
  the line of the mother, its fuel, the mother's fuel, how the mutation was drawn (1: a new value, 2: a step of
  0.1), and the state of the world at the start of that step: the mean fuel of all predators and the share of them
  that bring at most LOW.
- **Twins.** For every fuel line a later newborn whose fuel is its mother's is marked as its twin: the next such
  newborn that is not yet the twin of an earlier line (the lines that wait are served in the order they started,
  one newborn each). So a twin is born after its line, in the same step or a later one, is placed by the same rule,
  and its fuel did not change; the world at its birth need not be in the state it was in at the line's start. A
  twin starts a marked line with a number of its own (the predators of the start are marked line 0); every newborn
  that is not a twin is of its mother's marked line.
- **Descendants after a set time.** For every fuel line and every twin: how many predators descending from its
  first predator (that predator included, and whatever their fuel became later) are alive at the end of the step
  `horizons[h]` steps after its start; -1 where the run ended before that.
- **Who is there.** At every row: every fuel line with a living predator, and how many.
- **The pedigree** (for the tests, when `ped_cap` is above 0): per predator its mother, the steps of its birth and
  death, its fuel, its fuel line and its marked line.

`overflow` counts what did not fit in the tables (it must be 0); `faults` also counts, at every row, each predator
whose fuel is not that of its fuel line. `ended` is the last step that was run and the predators left then (a run
stops before its last step only when fewer than two are left).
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

__all__ = ["CAMP_SUMS", "CLASSES", "COLUMNS", "HERE", "LOW", "MEASURES", "SELF", "STATES", "SUMS", "simulate"]

LOW = 0.15                                   # a predator that brings at most this much fuel: the screen's bar for lost


@njit(cache=True)
def _mutate_kind(v, chance):
    """_mutate_at of camp_fire_random_birth_cause: the same draws in the same order. Returns the value and how it
    was drawn: 0 no mutation, 1 a new value, 2 a step of 0.1 up or down."""
    if np.random.random() >= chance:
        return v, 0
    if np.random.random() < 0.5:
        return np.random.random(), 1
    return min(1.0, max(0.0, v + (0.1 if np.random.random() < 0.5 else -0.1))), 2


@njit(cache=True)
def _count(line, born, parent, clade, t, reach, by):
    """Adds `by` to the living descendants of a line and of every line it descends from, as far up as lines that
    started at most `reach` steps ago (an older line is read no more, and every line above it is older still)."""
    while line >= 0 and t - born[line] <= reach:
        clade[line] += by
        line = parent[line]


@njit(cache=True)
def simulate(seed, k, hunt, look, places, join, wander, shuffle, fire, birth, start_fuel, evolve, follow,
             home, hearth_rule, start_move, steps, every, switch, factor, horizons, cap, snap_cap, ped_cap):
    """Returns what camp_fire_random_birth_cause returns (the rows, the sums per state, the sums per state and class
    of camp, `faults` and `mutated`) and the record of descent (see the top of this file): the fuel lines (step of
    the start, line of the mother, fuel, mother's fuel, kind of mutation, mean fuel and share of low fuel at the
    start, descendants after each horizon), the twins (step, marked line of the mother, the fuel line it is the
    twin of, descendants after each horizon), who is there at every row (the first entry of each row in the two
    lists, the lines, their numbers), `overflow`, the pedigree (mother, born, died, fuel, fuel line, marked
    line) and `ended` (the last step run, the predators left then). The settings are those of
    camp_fire_random_birth_cause without `mixed`, and four more: the horizons
    (whole numbers of steps), the most lines and twins (`cap`), the most entries of who is there (`snap_cap`) and
    the most predators in the pedigree (`ped_cap`; 0: no pedigree)."""
    np.random.seed(seed)
    later = MUTATION * factor
    spans = len(horizons)
    oldest = horizons.max()                            # lines older than this are read no more
    c_born, c_parent = np.zeros(cap, np.int64), np.full(cap, -1)
    c_fuel, c_from, c_kind = np.zeros(cap), np.full(cap, np.nan), np.zeros(cap, np.int64)
    c_mean, c_low = np.full(cap, np.nan), np.full(cap, np.nan)
    c_clade, c_size = np.zeros(cap, np.int64), np.full((cap, spans), -1)
    m_born, m_parent, m_pair = np.zeros(cap, np.int64), np.full(cap, -1), np.full(cap, -1)
    m_clade, m_size = np.zeros(cap, np.int64), np.full((cap, spans), -1)
    clones, marks, paired, overflow = 1, 1, 1, 0         # line 0 and marked line 0: the predators of the start
    c_next, m_next = np.zeros(spans, np.int64), np.zeros(spans, np.int64)
    clone, mark = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.int64)
    snap_first = np.zeros(steps // every + 1, np.int64)
    snap_id, snap_n = np.zeros(snap_cap, np.int64), np.zeros(snap_cap, np.int64)
    snaps = 0
    stamp, tally = np.zeros(cap, np.int64), np.zeros(cap, np.int64)
    pid = np.zeros(SPACE, np.int64)
    p_mother, p_born, p_died = np.full(ped_cap, -1), np.zeros(ped_cap, np.int64), np.full(ped_cap, -1)
    p_fuel, p_clone, p_mark = np.zeros(ped_cap), np.zeros(ped_cap, np.int64), np.zeros(ped_cap, np.int64)
    people = 0
    mutated = np.zeros((2, 2))                           # counting, new: births and fuel mutations per phase
    camp, alive = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)
    energy, fuel, move = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    ground, roamed = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_)      # the hunting ground; who ever moved
    hearth = np.zeros(SPACE, np.int64)                   # the camp whose fire warms it
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = start_fuel
        ground[i] = camp[i]
        hearth[i] = camp[i]
        move[i] = start_move
        if ped_cap > 0:                                  # record: the predators of the start
            if people < ped_cap:
                pid[i] = people
                p_fuel[people] = fuel[i]
            else:
                overflow += 1
            people += 1
    c_fuel[0] = start_fuel
    c_clade[0], m_clade[0] = n, n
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
    last = 0                                             # record: the last step that was run
    for t in range(1, steps + 1):
        last = t
        for g in range(CAMPS):
            prey[g] += PREY_GROWTH * prey[g] * (1 - prey[g] / PREY_MAX) + 0.001
        heat[:] = 0.0
        for i in range(n):
            if fuel[i] > 0:
                heat[camp[i] if fire == OWN else np.random.randint(CAMPS)] += G0 * fuel[i]
        everybody = 0.0                                  # counting: the state of this step and the class of each camp
        lows = 0                                         # record: who brings at most LOW
        for i in range(n):
            everybody += fuel[i]
            if fuel[i] <= LOW:
                lows += 1
        mean_now, low_now = everybody / n, lows / n      # record: the world at the start of this step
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
                _count(clone[i], c_born, c_parent, c_clade, t, oldest, -1)     # record
                _count(mark[i], m_born, m_parent, m_clade, t, oldest, -1)
                if ped_cap > 0 and pid[i] < ped_cap:
                    p_died[pid[i]] = t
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
                    value, kind = _mutate_kind(fuel[i], MUTATION if phase == 0 else later)
                    fuel[n] = value
                    mutated[phase, 0] += 1
                    if kind > 0:
                        mutated[phase, 1] += 1
                else:
                    fuel[n] = fuel[i]
                    kind = 0
                clone[n], mark[n] = clone[i], mark[i]    # record: the lines of the newborn
                if fuel[n] != fuel[i]:                   # a fuel line starts
                    if clones < cap:
                        c_born[clones], c_parent[clones], c_kind[clones] = t, clone[i], kind
                        c_fuel[clones], c_from[clones] = fuel[n], fuel[i]
                        c_mean[clones], c_low[clones] = mean_now, low_now
                        clone[n] = clones
                        clones += 1
                    else:
                        overflow += 1
                elif paired < clones:                    # the twin of the oldest fuel line without one
                    if marks < cap:
                        m_born[marks], m_parent[marks], m_pair[marks] = t, mark[i], paired
                        mark[n] = marks
                        marks += 1
                    else:
                        overflow += 1
                    paired += 1
                _count(clone[n], c_born, c_parent, c_clade, t, oldest, 1)
                _count(mark[n], m_born, m_parent, m_clade, t, oldest, 1)
                if ped_cap > 0:
                    if people < ped_cap:
                        pid[n] = people
                        p_mother[people], p_born[people], p_fuel[people] = pid[i], t, fuel[n]
                        p_clone[people], p_mark[people] = clone[n], mark[n]
                    else:
                        pid[n] = ped_cap
                        overflow += 1
                    people += 1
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
                clone[m], mark[m], pid[m] = clone[i], mark[i], pid[i]          # record
                m += 1
        n = m
        for a in range(spans):                           # record: the descendants of the lines that are now this old
            while c_next[a] < clones and c_born[c_next[a]] + horizons[a] <= t:
                c_size[c_next[a], a] = c_clade[c_next[a]]
                c_next[a] += 1
            while m_next[a] < marks and m_born[m_next[a]] + horizons[a] <= t:
                m_size[m_next[a], a] = m_clade[m_next[a]]
                m_next[a] += 1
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
                r = t // every                           # record: who is there, fuel line by fuel line
                snap_first[r - 1] = snaps
                for i in range(n):
                    c = clone[i]
                    if stamp[c] != r:
                        stamp[c], tally[c] = r, 0
                        if snaps < snap_cap:
                            snap_id[snaps] = c
                            snaps += 1
                        else:
                            overflow += 1
                    tally[c] += 1
                    if fuel[i] != c_fuel[c]:
                        faults += 1
                for s in range(snap_first[r - 1], snaps):
                    snap_n[s] = tally[snap_id[s]]
                snap_first[r] = snaps
            for i in range(n):
                anc[i] = i
    lines = (c_born[:clones], c_parent[:clones], c_fuel[:clones], c_from[:clones], c_kind[:clones], c_mean[:clones],
             c_low[:clones], c_size[:clones])
    twins = (m_born[:marks], m_parent[:marks], m_pair[:marks], m_size[:marks])
    there = (snap_first, snap_id[:snaps], snap_n[:snaps])
    pedigree = (p_mother[:min(people, ped_cap)], p_born[:min(people, ped_cap)], p_died[:min(people, ped_cap)],
                p_fuel[:min(people, ped_cap)], p_clone[:min(people, ped_cap)], p_mark[:min(people, ped_cap)])
    ended = np.array([last, n])                          # record: the last step run and the predators left then
    return rows, sums, camp_sums, faults, mutated, lines, twins, there, overflow, pedigree, ended
