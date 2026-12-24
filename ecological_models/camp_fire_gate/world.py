"""The camp fire world (../camp_fire_screen/world.py, fire and birth in the own camp) with a gate by standing.

Added to the camp fire, every step (PREREG.md in this folder):
  - standing: each predator at a fire is seen by its camp with chance SEE; its seen fuel is then its fuel trait. A newborn
    is unseen (-1) until first seen;
  - strictness s, a third inherited trait (mutation as for fuel and move);
  - gate: a predator that tries to join a camp (a follower moving to a warmer camp, or an outcast coming back) is judged by
    one member of that camp drawn at random from those at its fire at the start of the step that are still there (not
    the predator itself). The judge refuses if it meets
    its own standard (own fuel >= own s) and the newcomer's seen fuel is below s; an unseen newcomer is admitted; a camp
    with no member left at its fire admits;
  - expulsion: with chance EXPEL per step a predator at a fire is judged by a random camp-mate in the same way; if refused,
    it becomes an outcast: no warmth, it brings no fuel and pays none, it keeps hunting from its camp, and with chance LOOK per
    step it applies to its own camp or one next to it;
  - crowding (optional): warmth per head is multiplied by 7 / n in a camp with n > 7 predators at its fire.
Gate modes: NONE (no gate; with crowd False this is the camp fire exactly, same random numbers), REAL, SHUF (the judge looks
at the seen fuel of a random predator instead of the newcomer's), RAND (refuse with chance p_join or p_expel whenever a judge
meeting its own standard is found, whatever the newcomer's standing).
Newborns join the mother's camp (or one next to it) without a gate, as in the camp fire.
"""

import numpy as np
from numba import njit

from ecological_models.camp_fire_screen.world import (BIRTH, CAMPS, CATCH, CHILD, DEPTH, G0, LEAVE, LOOK, PLACES, PREY_ENERGY,
                                                       PREY_GROWTH, PREY_MAX, SAVE, SIDE, SPACE, UPKEEP, _measure, _mutate,
                                                       _near)
from ecological_models.camp_fire_screen.world import FIELDS as FIRE_FIELDS

SEE = 0.8                       # chance per step that a predator at a fire is seen by its camp
EXPEL = 1 / 75                  # chance per step that a predator at a fire is judged by a camp-mate (as LOOK)
COMFORT = 7                     # predators a fire warms fully; beyond, warmth per head falls as COMFORT / n
NONE, REAL, SHUF, RAND = 0, 1, 2, 3
FIELDS = FIRE_FIELDS + ("strict", "outcasts", "at_fire_size", "join_tries", "join_refused", "expel_tries", "expel_refused")


@njit(cache=True)
def _judge(to, i, n, gate, p_refuse, start, members, camp, out, alive, fuel, strict, seen):
    """1 if camp `to` refuses predator i, else 0; -1 if no decision was made. The judge is drawn at random among the
    predators listed at that fire at the start of the step that are still alive and at it, other than i itself; -1 if there
    is none, or if the judge does not meet its own standard (own fuel below own strictness)."""
    cnt = start[to + 1] - start[to]
    valid = 0
    for p in range(start[to], start[to] + cnt):
        j = members[p]
        if j != i and alive[j] and not out[j] and camp[j] == to:
            valid += 1
    if valid == 0:
        return -1
    pick = np.random.randint(valid)
    j = -1
    for p in range(start[to], start[to] + cnt):
        c = members[p]
        if c != i and alive[c] and not out[c] and camp[c] == to:
            if pick == 0:
                j = c
                break
            pick -= 1
    if fuel[j] < strict[j]:
        return -1
    if gate == RAND:
        return 1 if np.random.random() < p_refuse else 0
    v = seen[i] if gate == REAL else seen[np.random.randint(n)]
    if v < 0:
        return 0
    return 1 if v < strict[j] else 0


@njit(cache=True)
def simulate(seed, k, hunt, places, start_fuel, start_strict, gate, crowd, p_join, p_expel, steps, every):
    """Returns one row of FIELDS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
    k: cost of a full helper per step, in energy (the camp fire's k x G0). Fuel, move and strictness all evolve."""
    np.random.seed(seed)
    camp, alive, out = np.zeros(SPACE, np.int64), np.zeros(SPACE, np.bool_), np.zeros(SPACE, np.bool_)
    energy, fuel, move = np.zeros(SPACE), np.zeros(SPACE), np.zeros(SPACE)
    strict, seen = np.zeros(SPACE), np.zeros(SPACE)
    anc = np.zeros(SPACE, np.int64)
    n = 7 * CAMPS
    for i in range(n):
        camp[i], energy[i], anc[i] = i % CAMPS, CHILD + np.random.random() * (BIRTH - CHILD), i
        fuel[i] = start_fuel
        strict[i] = start_strict
        seen[i] = start_fuel
    prey = np.full(CAMPS, 0.6 * PREY_MAX)
    heat = np.zeros(CAMPS)
    order, size = np.arange(SPACE), np.full(CAMPS, 7)
    start, members, fill = np.zeros(CAMPS + 1, np.int64), np.zeros(SPACE, np.int64), np.zeros(CAMPS, np.int64)
    at0 = np.zeros(CAMPS, np.int64)
    rows = np.full((steps // every, len(FIELDS)), np.nan)
    births, warmth, eaters = 0, 0.0, 0
    jt, jr, et, er = 0, 0, 0, 0
    top = SAVE * UPKEEP
    for t in range(1, steps + 1):
        for g in range(CAMPS):
            prey[g] += PREY_GROWTH * prey[g] * (1 - prey[g] / PREY_MAX) + 0.001
        heat[:] = 0.0
        for i in range(n):
            if fuel[i] > 0 and not out[i]:
                heat[camp[i]] += G0 * fuel[i]
        if gate != NONE or crowd:                     # predators at each fire at the start of the step
            at0[:] = 0
            for i in range(n):
                if not out[i]:
                    at0[camp[i]] += 1
            start[0] = 0
            for c in range(CAMPS):
                start[c + 1] = start[c] + at0[c]
                fill[c] = start[c]
            for i in range(n):
                if not out[i]:
                    members[fill[camp[i]]] = i
                    fill[camp[i]] += 1
        if gate != NONE:
            for i in range(n):
                if not out[i] and np.random.random() < SEE:
                    seen[i] = fuel[i]
        now = n
        for i in range(now):
            order[i] = i
        for i in range(now - 1, 0, -1):
            j = np.random.randint(i + 1)
            order[i], order[j] = order[j], order[i]
        for q in range(now):
            i = order[q]
            alive[i] = True
            if out[i]:
                h = 0.0
                saved = 0.0
                energy[i] -= UPKEEP
            else:
                h = heat[camp[i]]
                saved = min(top, h)
                if crowd and at0[camp[i]] > COMFORT:
                    saved *= COMFORT / at0[camp[i]]
                warmth += saved
                eaters += 1
                energy[i] -= UPKEEP - saved + k * fuel[i]
            g = _near(camp[i], hunt)
            if prey[g] >= 1 and np.random.random() < CATCH * prey[g]:
                prey[g] -= 1
                energy[i] += PREY_ENERGY
            if energy[i] <= 0:
                alive[i] = False
                if not out[i]:
                    size[camp[i]] -= 1
                continue
            if energy[i] >= BIRTH and n < SPACE and n < places * CAMPS:
                energy[i] -= CHILD
                energy[n], alive[n], anc[n], out[n] = CHILD, True, anc[i], False
                camp[n] = _near(camp[i], 1) if np.random.random() < LEAVE else camp[i]
                reach = 1
                while size[camp[n]] >= places:           # full: look near by, then further away
                    camp[n] = _near(camp[i], min(reach, SIDE // 2))
                    reach += 1
                size[camp[n]] += 1
                fuel[n] = _mutate(fuel[i])
                move[n] = _mutate(move[i])
                strict[n] = _mutate(strict[i]) if gate != NONE else strict[i]
                seen[n] = -1.0
                births += 1
                n += 1
            if out[i]:
                if np.random.random() < LOOK:
                    to = _near(camp[i], 1)
                    if size[to] < places:
                        d = _judge(to, i, n, gate, p_join, start, members, camp, out, alive, fuel, strict, seen)
                        if d >= 0:
                            jt += 1
                            jr += d
                        if d != 1:
                            out[i] = False
                            camp[i] = to
                            size[to] += 1
                continue
            if move[i] > 0 and np.random.random() < LOOK and np.random.random() < move[i]:
                to = _near(camp[i], hunt)
                if min(top, heat[to] + G0 * fuel[i]) > min(top, h) and to != camp[i] and size[to] < places:
                    d = -1
                    if gate != NONE:
                        d = _judge(to, i, n, gate, p_join, start, members, camp, out, alive, fuel, strict, seen)
                        if d >= 0:
                            jt += 1
                            jr += d
                    if d != 1:
                        size[camp[i]] -= 1
                        size[to] += 1
                        camp[i] = to
            if gate != NONE and np.random.random() < EXPEL:
                d = _judge(camp[i], i, n, gate, p_expel, start, members, camp, out, alive, fuel, strict, seen)
                if d >= 0:
                    et += 1
                    er += d
                if d == 1:
                    out[i] = True
                    size[camp[i]] -= 1
        m = 0
        for i in range(n):
            if alive[i]:
                camp[m], energy[m], fuel[m], move[m], anc[m] = camp[i], energy[i], fuel[i], move[i], anc[i]
                strict[m], seen[m], out[m] = strict[i], seen[i], out[i]
                m += 1
        n = m
        if n < 2:
            break
        if t % DEPTH == 0:
            if t % every == 0:
                heat[:] = 0.0
                for i in range(n):
                    if not out[i]:
                        heat[camp[i]] += G0 * fuel[i]
                row = rows[t // every - 1]
                _measure(n, camp, fuel, move, anc, heat, k, hunt, row)
                row[11], row[12] = warmth / max(1, eaters) / top, births / max(1, eaters)
                nf = len(FIRE_FIELDS)
                row[nf] = strict[:n].mean()
                n_out = 0
                for i in range(n):
                    if out[i]:
                        n_out += 1
                row[nf + 1] = n_out / n
                at = np.zeros(CAMPS)
                for i in range(n):
                    if not out[i]:
                        at[camp[i]] += 1
                s2 = 0.0
                for i in range(n):
                    if not out[i]:
                        s2 += at[camp[i]]
                row[nf + 2] = s2 / max(1, n - n_out)          # size of the fire a predator sits at, averaged over predators
                row[nf + 3], row[nf + 4], row[nf + 5], row[nf + 6] = jt, jr, et, er
                births, warmth, eaters = 0, 0.0, 0
                jt, jr, et, er = 0, 0, 0, 0
            for i in range(n):
                anc[i] = i
    return rows


def summary(rows):
    """Averages over the recorded rows; decision and refusal counts summed over them (0 if no row was recorded)."""
    ok = ~np.isnan(rows[:, 0])
    r = rows[ok]
    m = dict(zip(FIELDS, r.mean(axis=0) if len(r) else np.full(len(FIELDS), np.nan)))
    for f in ("join_tries", "join_refused", "expel_tries", "expel_refused"):
        m[f] = float(r[:, FIELDS.index(f)].sum()) if len(r) else 0.0
    m["join_refusal_rate"] = m["join_refused"] / max(1.0, m["join_tries"])
    m["expel_rate"] = m["expel_refused"] / max(1.0, m["expel_tries"])
    m["decisions"] = m["join_tries"] + m["expel_tries"]
    m["refusals"] = m["join_refused"] + m["expel_refused"]
    m["rows"] = int(len(r))
    return m
