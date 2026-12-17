"""Foragers who share carcasses that rot: the world (PREREG.md has the rules and the reasons).

One unit of energy is one day of upkeep. Day: pair up who has no partner -> catch -> gift within the pair -> eat -> pay -> birth ->
other deaths -> rot -> separation. Energy rules and the order of the day are those of the calculation in
PredPreyGrass/research_notes/forager_nonlinear_food_value/partial_decay.py.
"""
import numpy as np
from numba import njit

BIRTH, NEWBORN, BODY, GIFT = 12, 5, 24, 2
KEEP = 11                                                    # levels 0 to 10: tenths of a carcass it keeps, beyond what it can eat today
LIMIT = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8, 10**9])         # gives only while the partner is behind by fewer gifts; last always
FORGET = np.array([0, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1.0])  # daily chance to strike one gift off the partner's debt
LEVELS = np.array([KEEP, len(LIMIT), len(FORGET)])
START = (1, 2, 2)                                            # keeps a tenth of a carcass, limit 2, forgets 0.02 a day
NEVER = (1, 0, 2)                                            # the same, but never gives
STINGY = 6                                                   # cheater: never gives, or keeps at least six tenths of a carcass
X, Y, K, L, F, MATE, DEBT, TAG, ID, PARENT = range(10)       # columns of the population table
COLUMNS = 10
MAXN = 4000
EAT, FAIL, UNSEEN = 2, 0.05, 0.05                            # most it can eat in a day; chance a gift fails; chance the receiver forgets it
# carcasses a day that feed 200 foragers who never give, by (carcass, half-life in days, daily chance of another death)
SUPPLY = {(10, 1, 0.0): 46.4, (10, 1, 0.01): 50.5, (10, 2, 0.0): 36.1, (10, 2, 0.01): 39.4,
          (20, 1, 0.0): 35.9, (20, 1, 0.01): 39.3, (20, 2, 0.0): 25.8, (20, 2, 0.01): 28.5,
          (40, 1, 0.0): 28.9, (40, 1, 0.01): 31.9, (40, 2, 0.0): 19.6, (40, 2, 0.01): 21.9}
SEPARATE = (0.01, 0.05)                                      # daily chance that a pair parts
ECOLOGIES = [(*e, s) for e in SUPPLY for s in SEPARATE]
STATS = 15                                                   # per window: see `live`


def population(n, kind, seed):
    """n unpaired foragers of one type, with body energy drawn at random between 5 and 11 and empty hands."""
    p = np.zeros((MAXN, COLUMNS), np.int64)
    p[:n, ID], p[:n, PARENT] = np.arange(1, n + 1), -np.arange(1, n + 1)          # nobody related at the start
    p[:n, X] = np.random.default_rng(seed).integers(NEWBORN, BIRTH, n)
    p[:n, K], p[:n, L], p[:n, F] = kind
    p[:, MATE] = -1
    return p


NOBODY = np.zeros((0, 4))


def run(pop, n, eco, days, seed, window=None, mutation=0.0, shuffled=False, stop=False, cast=NOBODY):
    P, half, mu, sep = eco
    return live(pop, n, days, window or days, P, EAT, float(half), SUPPLY[eco[:3]], mu, sep, FAIL, UNSEEN, mutation, shuffled, stop,
                cast, seed)


@njit(cache=True)
def live(pop, n, days, window, P, A, half, supply, mu, sep, fail, unseen, mutation, shuffled, stop, cast, seed, size=1):
    """Runs `days` days on pop[:n] in place. Returns n, the days lived, one row of sums per window, and lives and births per cast member:
    0 forager-days, 1 chances to give, 2 gifts, 3 births, 4 deaths, 5 carcasses, 6 eaten, 7 sum of keep levels, 8 never-givers, 9 always-givers,
    10 sum of forget, 11 sum of limit over those who have one, 12 cheaters,
    13 pairs formed, 14 of those between parent and child or between siblings.
    stop: end when everybody or nobody has a tag.
    size: how many times larger the body stores are (birth, newborn, most it can hold), so that lives are longer (long_lives.py).
    cast (rows: chance, keep, limit, forget): a newborn's type is drawn from these instead of inherited; its tag is the row number."""
    np.random.seed(seed)
    rho, cap = 0.5 ** (1 / half), 2 * P + GIFT
    birth, newborn, body = size * BIRTH, size * NEWBORN, size * BODY
    out, tally = np.zeros((days // window, STATS)), np.zeros((max(1, len(cast)), 2))
    free, use = np.empty(MAXN, np.int64), np.empty(MAXN, np.int64)
    born = max(pop[:n, ID].max(), pop[:n, PARENT].max()) + 1    # never the number of a dead parent whose children live
    for day in range(days):
        o = out[day // window]
        m = 0
        for i in range(n):
            if pop[i, MATE] < 0:
                free[m] = i
                m += 1
        while m > 1:                                         # random pairs; with an odd number one waits
            j = np.random.randint(m)
            a, free[j] = free[j], free[m - 1]
            j = np.random.randint(m - 1)
            b, free[j] = free[j], free[m - 2]
            m -= 2
            pop[a, MATE], pop[b, MATE], pop[a, DEBT], pop[b, DEBT] = b, a, 0, 0
            o[13] += 1
            o[14] += pop[a, PARENT] == pop[b, ID] or pop[b, PARENT] == pop[a, ID] or pop[a, PARENT] == pop[b, PARENT]
        q = min(1.0, supply / n)
        for i in range(n):
            if np.random.random() < q:
                pop[i, Y] = min(cap, pop[i, Y] + P)
                o[5] += 1
        for i in range(n):                                   # whose debt it looks at: its partner's, or that of a random other pair
            use[i] = pop[i, DEBT]
            if shuffled and pop[i, MATE] >= 0 and n > 3:
                j = i
                while j == i or j == pop[i, MATE] or pop[j, MATE] < 0:
                    j = np.random.randint(n)
                use[i] = pop[j, DEBT]
        m = 0
        for i in range(n):
            j = pop[i, MATE]
            if j < 0 or pop[j, Y] > 0 or pop[i, Y] < A + GIFT:
                continue
            o[1] += 1
            if pop[i, L] == 0:                               # never gives, also not when it received more than it gave
                continue
            if pop[i, Y] >= A + pop[i, K] * P // 10 + GIFT and use[i] < LIMIT[pop[i, L]] and np.random.random() >= fail:
                o[2] += 1
                pop[i, Y] -= GIFT
                pop[i, DEBT] += 1
                if np.random.random() >= unseen:
                    pop[j, DEBT] -= 1
                free[m] = j                                  # handed over after the loop, so that nobody passes a gift on
                m += 1
        for a in range(m):
            pop[free[a], Y] += GIFT
        old = n
        for i in range(old):
            e = min(A, pop[i, Y], body - pop[i, X])
            o[6] += e
            pop[i, X] += e - 1
            z = (pop[i, Y] - e) * rho
            pop[i, Y] = int(z) + (np.random.random() < z - int(z))
            if pop[i, DEBT] > 0 and np.random.random() < FORGET[pop[i, F]]:
                pop[i, DEBT] -= 1
            if pop[i, X] >= birth:
                pop[i, X] -= newborn
                o[3] += 1
                pop[n] = pop[i]
                pop[n, X], pop[n, Y], pop[n, MATE], pop[n, DEBT] = newborn, 0, -1, 0
                pop[n, PARENT], pop[n, ID] = pop[i, ID], born
                born += 1
                if len(cast):
                    if day * 10 >= days:                     # the first tenth is settling
                        tally[pop[i, TAG], 1] += 1
                    u, t = np.random.random(), 0
                    while u >= cast[t, 0] and t < len(cast) - 1:
                        u -= cast[t, 0]
                        t += 1
                    pop[n, TAG] = t
                    for c in range(3):
                        pop[n, K + c] = int(cast[t, 1 + c])
                if np.random.random() < mutation:
                    t = np.random.randint(3)
                    c, levels = pop[n, K + t], LEVELS[t]
                    if np.random.random() < 0.5:             # half of the mutations: one level up or down, the others any other level
                        c += 1 if np.random.random() < 0.5 else -1
                        pop[n, K + t] = min(max(c, 0), levels - 1)
                    else:
                        pop[n, K + t] = (c + 1 + np.random.randint(levels - 1)) % levels
                n += 1
            if np.random.random() < mu:
                pop[i, X] = 0
        o[0] += old
        for i in range(old):
            if pop[i, MATE] > i and np.random.random() < sep:
                pop[pop[i, MATE], MATE] = -1
                pop[i, MATE] = -1
        for i in range(old - 1, -1, -1):                     # the dead leave; the last row moves into the gap
            if pop[i, X] > 0:
                continue
            o[4] += 1
            if len(cast) and day * 10 >= days:
                tally[pop[i, TAG], 0] += 1
            if pop[i, MATE] >= 0:
                pop[pop[i, MATE], MATE] = -1
            n -= 1
            if i < n:
                pop[i] = pop[n]
                if pop[i, MATE] >= 0:
                    pop[pop[i, MATE], MATE] = i
        tagged = 0
        for i in range(n):
            o[7] += pop[i, K]
            o[8] += pop[i, L] == 0
            o[9] += pop[i, L] == len(LIMIT) - 1
            o[10] += FORGET[pop[i, F]]
            if pop[i, L] < len(LIMIT) - 1:
                o[11] += LIMIT[pop[i, L]]
            o[12] += pop[i, L] == 0 or pop[i, K] >= STINGY
            tagged += pop[i, TAG]
        if n < 4 or 2 * n > MAXN or (stop and (tagged == 0 or tagged == n)):
            return n, day + 1, out, tally
    return n, days, out, tally
