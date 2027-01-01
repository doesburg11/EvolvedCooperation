"""Social-learning screen: who should learn a changing best food, and how? No cooperation in this model.

Part A (rogers): Rogers (1988, American Anthropologist 90:819-831) in a finite population. Two environmental states;
each generation the state is perturbed with probability u and is then equally likely to be either. Individual learners
always know the state at fitness cost b*c; social learners take the behaviour of a random member of the previous
generation at cost b*s (a proportional reduction of b, as in his equation 2).

Part B (run): overlapping lives, an energy store, births at a threshold, a fixed food flow shared by all.
Each individual carries three chances: z (find out at birth, at cost c), p (otherwise: copy a random living individual
rather than guess) and r (after a poor first meal: find out, at cost c). The four ways of learning are corners:
  I tries itself at once          z=1
  G guesses, tries if poor        z=0 p=0 r=1
  S copies, never tries           z=0 p=1 r=0
  C copies, tries if poor         z=0 p=1 r=1
Learning happens in youth only; afterwards an individual keeps its food for life, also when the best food changes.
shuffled=True replaces the copied food by a random one (the copy then carries no information, so C behaves as G).
"""
import numpy as np
from numba import njit

I, G, S, C = 0, 1, 2, 3
TYPE_GENES = np.array([[1.0, 0.0, 1.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0], [0.0, 1.0, 1.0]])


def rogers_equilibrium(u, c, s=0.0):
    """Share of social learners at Rogers' equilibrium (0 if they cannot invade)."""
    if (1 - u) * (1 - s) <= 1 - c:
        return 0.0
    return 1 - (1 - c) * u / ((1 - u) * (c - s))


@njit(cache=True)
def rogers(seed, n, gens, burn, u, b, c, s, mu, start):
    """Wright-Fisher in counts: genetic parents (in proportion to fitness) and copied behaviours are independent draws
    from the previous generation, so binomial counts have exactly the distribution of a loop over individuals.
    Returns mean share of social learners, and mean fitness of the population, from generation `burn` on."""
    np.random.seed(seed)
    env = 0
    k = int(round(start * n))  # social learners
    ones = 0  # individuals showing behaviour 1
    w_i = 1 + b * (1 - c)
    sum_p = sum_w = 0.0
    for t in range(gens):
        if np.random.random() < u:
            env = np.random.randint(0, 2)
        k1 = np.random.binomial(k, ones / n)  # social learners that copied behaviour 1
        right = k1 if env == 1 else k - k1
        w_s = k + b * (1 - s) * (2 * right - k)  # summed fitness of social learners
        tot = w_s + (n - k) * w_i
        if t >= burn:
            sum_p += k / n
            sum_w += tot / n
        ones = k1 + (n - k if env == 1 else 0)
        x = w_s / tot
        k = np.random.binomial(n, min(1.0, max(0.0, x * (1 - mu) + (1 - x) * mu)))
    return sum_p / (gens - burn), sum_w / (gens - burn)


@njit(cache=True)
def _clip(x):
    return min(1.0, max(0.0, x))


@njit(cache=True)
def run(seed, steps, burn, T, c, a, shuffled, start, mu, allowed, sigma, flow, upkeep, d, e_birth, e_child, k_foods,
        n0, genes, intro_step, intro_n, intro_type, max_n):
    """start: type of the founders. mu: chance per birth of a mutation: to another type in `allowed`, or, with
    sigma > 0, a normal step in p and in r (z stays). intro_step >= 0: at that step intro_n random individuals get a
    label inherited by their offspring, and the genes of intro_type (-1: label only, the neutral marker).
    Returns out (after burn): mean population, share of steps-individuals of each type (by corner genes), share knowing
    the best food, mean p, mean r, final labelled share, births, learning payments, copies, minimum population;
    and the flag full (population reached max_n; the run stops there)."""
    if n0 >= max_n:
        raise ValueError("max_n must exceed n0")
    np.random.seed(seed)
    g = np.zeros((max_n, 3))
    e, food = np.zeros(max_n), np.zeros(max_n, np.int64)
    first, lab = np.zeros(max_n, np.int64), np.zeros(max_n, np.int64)
    best, n = 0, n0
    for i in range(n):
        g[i] = genes[start]
        e[i] = e_child + np.random.random() * (e_birth - e_child)
        food[i] = np.random.randint(0, k_foods)
    acc = np.zeros(9)  # individuals, I, G, S, C, knowing, p, r, steps
    births = pays = copies = 0
    nmin = n0
    full = False
    for t in range(steps):
        if t == intro_step:
            for q in range(min(intro_n, n)):  # distinct individuals
                while True:
                    i = np.random.randint(0, n)
                    if lab[i] == 0:
                        break
                lab[i] = 1
                if intro_type >= 0:
                    g[i] = genes[intro_type]
        if np.random.random() < 1.0 / T:
            best = (best + np.random.randint(1, k_foods)) % k_foods
        share = flow / n
        for i in range(n):  # meals, and youngsters with a poor first meal may try for themselves
            ok = food[i] == best
            e[i] += share * (1.0 if ok else a) - upkeep
            if first[i]:
                first[i] = 0
                if not ok and np.random.random() < g[i, 2]:
                    e[i] -= c
                    food[i] = best
                    pays += t >= burn
        m = 0
        for i in range(n):  # deaths
            if e[i] > 0 and np.random.random() >= d:
                if m != i:
                    g[m], e[m], food[m], first[m], lab[m] = g[i], e[i], food[i], first[i], lab[i]
                m += 1
        n = m
        if n == 0:
            nmin = 0
            break
        for i in range(m):  # births; newborns copy only from individuals alive before this step's births
            if e[i] < e_birth:
                continue
            if n == max_n:
                full = True
                break
            e[i] -= e_child
            j = n
            n += 1
            births += t >= burn
            g[j], e[j], first[j], lab[j] = g[i], e_child, 0, lab[i]
            if mu > 0 and np.random.random() < mu:
                if sigma > 0:
                    g[j, 1] = _clip(g[j, 1] + np.random.normal(0, sigma))
                    g[j, 2] = _clip(g[j, 2] + np.random.normal(0, sigma))
                else:
                    while True:
                        k = allowed[np.random.randint(0, len(allowed))]
                        if (genes[k] != g[i]).any():
                            break
                    g[j] = genes[k]
            if np.random.random() < g[j, 0]:
                food[j] = best
                e[j] -= c
                pays += t >= burn
            else:
                first[j] = 1
                if np.random.random() < g[j, 1]:
                    food[j] = food[np.random.randint(0, m)]
                    copies += t >= burn
                    if shuffled:
                        food[j] = np.random.randint(0, k_foods)
                else:
                    food[j] = np.random.randint(0, k_foods)
        if n == max_n:
            full = True
        if full:
            break
        nmin = min(nmin, n)
        if t >= burn:
            acc[8] += 1
            acc[0] += n
            for i in range(n):
                if g[i, 0] == 1:
                    acc[1] += 1
                elif g[i, 1] < 0.5:
                    acc[2] += 1
                elif g[i, 2] < 0.5:
                    acc[3] += 1
                else:
                    acc[4] += 1
                acc[5] += food[i] == best
                acc[6] += g[i, 1]
                acc[7] += g[i, 2]
    out = np.zeros(13)
    if acc[8] > 0:
        out[0] = acc[0] / acc[8]
        out[1:8] = acc[1:8] / acc[0]
    out[8] = lab[:n].sum() / n if n else 0.0
    out[9], out[10], out[11], out[12] = births, pays, copies, nmin
    return out, full
