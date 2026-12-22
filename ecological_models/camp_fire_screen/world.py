"""Predators that rest in camps, share the warmth of a fire and hunt over a wide range.

Camps lie on a SIDE x SIDE torus, each with its own hunting ground with living prey. Every step, in this order:
  1. prey on each ground regrow (logistic);
  2. fuel: a predator with fuel trait x pays k * x energy. This gives every camp member, itself included, G0 * x less upkeep.
     Warmth from all fuel in a camp adds up, to a ceiling of SAVE * UPKEEP per head;
  3. predators act in random order: pay upkeep less warmth, hunt on a random ground within HUNT camps, starve at energy <= 0,
     give birth at BIRTH energy (the child gets CHILD energy from the parent and copies its traits, with mutation);
  4. with chance LOOK a predator sees a random camp within HUNT; if a member is warmer there than it is at home, it moves with
     chance = its trait `move` (a cheater can follow warm camps).
The number of predators follows from prey, starvation and births. A camp has `places` places around its fire: a full camp cannot
be joined, and a newborn that finds its camp full goes to one with room near by. (`places` = SPACE: no limit, as in trial 1.)

Controls (one change each):
  fire = RANDOM_CAMP: a predator still warms itself with its own fuel, but the warmth for others goes to a random camp each step.
  birth = RANDOM_CAMP: newborns start in a random camp (otherwise in the mother's camp, or with chance LEAVE in a camp next to it).
"""

import numpy as np
from numba import njit

SIDE = 12
CAMPS = SIDE * SIDE
UPKEEP, BIRTH, CHILD = 0.15, 12.0, 5.0   # PredPreyGrass values
SAVE = 0.30                              # the most that a fire saves, as a share of upkeep
G0 = SAVE * UPKEEP / 7                   # saving per head from one full helper: seven full helpers reach the ceiling
PREY_ENERGY, PREY_MAX, PREY_GROWTH, CATCH = 5.0, 40.0, 0.025, 0.0013
LOOK, LEAVE = 1 / 75, 0.10
MUTATION = 0.01                          # per trait and birth: half small steps of 0.1, half a new uniform value
DEPTH = 500                              # relatives: same ancestor alive DEPTH steps earlier (as in PredPreyGrass M0)
SPACE = 20000
PLACES = 14                              # twice the seven helpers that a full fire needs
OWN, RANDOM_CAMP = 0, 1
FIELDS = ("predators", "fuel", "move", "never", "camp_mates", "r", "r_c", "below_ceiling", "b", "c", "rb", "warmth",
          "births", "sorting")


@njit(cache=True)
def _near(camp, reach):
    x = (camp // SIDE + np.random.randint(-reach, reach + 1)) % SIDE
    y = (camp % SIDE + np.random.randint(-reach, reach + 1)) % SIDE
    return x * SIDE + y


@njit(cache=True)
def _mutate(v):
    if np.random.random() >= MUTATION:
        return v
    if np.random.random() < 0.5:
        return np.random.random()
    return min(1.0, max(0.0, v + (0.1 if np.random.random() < 0.5 else -0.1)))


@njit(cache=True)
def _overlap(a, b, hunt):
    """Chance that hunters from camps a and b choose the same ground, times (2 hunt + 1)^2."""
    dx, dy = abs(a // SIDE - b // SIDE), abs(a % SIDE - b % SIDE)
    dx, dy, w = min(dx, SIDE - dx), min(dy, SIDE - dy), 2 * hunt + 1
    return max(0, w - dx) * max(0, w - dy) / (w * w)


@njit(cache=True)
def _measure(n, camp, fuel, move, anc, heat, k, hunt, out):
    """Averages over predators now. Relatedness = (chance of a shared ancestor - chance for any pair) / (1 - that chance)."""
    same_all, pairs_all, same_camp, pairs_camp, same_w, w_all, below = 0, 0, 0, 0, 0.0, 0.0, 0
    kin_below = 0.0
    mates_below = 0.0
    for i in range(n):
        s_i, m_i = 0, 0
        for j in range(n):
            if i == j:
                continue
            s = 1 if anc[i] == anc[j] else 0
            same_all += s
            pairs_all += 1
            w = _overlap(camp[i], camp[j], hunt)
            same_w += w * s
            w_all += w
            if camp[i] == camp[j]:
                s_i += s
                m_i += 1
        same_camp += s_i
        pairs_camp += m_i
        if heat[camp[i]] < SAVE * UPKEEP:
            below += 1
            kin_below += s_i
            mates_below += m_i
    p = same_all / pairs_all
    out[0] = n
    out[1] = fuel[:n].mean()
    out[2] = move[:n].mean()
    out[3] = (fuel[:n] < 0.05).mean()
    out[4] = pairs_camp / n
    out[5] = (same_camp / max(1, pairs_camp) - p) / (1 - p)
    out[6] = (same_w / w_all - p) / (1 - p)
    out[7] = below / n
    out[8] = G0 * mates_below / n                             # b: energy saved by the others per unit of fuel trait
    out[9] = k - G0 * below / n                               # c: net cost to the helper
    total = np.zeros(CAMPS)
    for i in range(n):
        total[camp[i]] += fuel[i]
    mates = np.array([total[camp[i]] - fuel[i] for i in range(n)])
    spread = fuel[:n].var()                                   # sorting: rise in camp-mates' summed fuel per unit of own fuel
    out[13] = ((fuel[:n] - out[1]) * (mates - mates.mean())).mean() / spread if spread > 1e-12 else np.nan
    out[10] = G0 * (kin_below - p * mates_below) / (1 - p) / n  # sum over the others of r x saving


@njit(cache=True)
def simulate(seed, k, hunt, places, fire, birth, start_fuel, mixed, evolve, follow, steps, every):
    """Returns one row of FIELDS per `every` steps (a multiple of DEPTH); stops early if the predators die out.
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
    heat, extra = np.zeros(CAMPS), np.zeros(CAMPS)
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
                to = _near(camp[i], hunt)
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


def hamilton(rows):
    """Averages over rows, with what help brings and costs after competition for prey: r x b - r_c b against c (1 - r_c)."""
    m = dict(zip(FIELDS, np.nanmean(rows, axis=0)))
    gain, cost = m["rb"] - m["r_c"] * m["b"], m["c"] * (1 - m["r_c"])
    m["ratio"] = gain / cost if cost > 0 else float("inf")
    return m
