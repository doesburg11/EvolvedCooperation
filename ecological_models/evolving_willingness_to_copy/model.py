"""The lattice of `copying_your_partner` (Cohen et al. 2021) with an inherited willingness to copy.

Every individual has a type, which fixes how much it helps (GIVE), and a willingness w in {0, 1/4, 1/2, 3/4, 1}.
Each generation, in random order and each with chance 1/2, an individual
  1. plays the donation game with a random neighbour: helping costs c * give, the other gains b * give,
  2. meets a model, and each of the two may take over the other's type, with chance T * (own w).
The type comes from the parent and from copying; w only from the parent. Parents are drawn in proportion to fitness
(1 + average payoff), from the whole population or from the neighbourhood.

Who is met for copying: PARTNER the one just played with, NEIGHBOUR a newly drawn neighbour (the paper's lattice),
ANYONE a random individual from the whole population (control: copying without the link to helping).
"""
import numpy as np
from numba import njit

from ecological_models.copying_your_partner.model import _neighbour

D, H, C, MARK_C, MARK_D = 0, 1, 2, 3, 4    # the marks help like C and like D: labels, inherited and copied like a type
GIVE = np.array([0.0, 0.5, 1.0, 1.0, 0.0])
LEVELS = 5                                  # w = level / 4
PARTNER, NEIGHBOUR, ANYONE = 0, 1, 2


def never_copier_growth(b, c, h=1.0):
    """Infinite population: growth of a rare type that gives 1-h of the help and never copies, among full helpers.

    Its partner always helps and it never changes type, so its own line grows by (1+b-(1-h)c)/(1+b-c), whatever T and
    alpha are; those who copy it only add to that.
    """
    return (1 + b - (1 - h) * c) / (1 + b - c)


@njit(cache=True)
def _generation(t, w, t2, w2, pay, cnt, order, n, b, c, T, who, local, mu_t, mu_w):
    N = n * n
    pay[:] = 0.0
    cnt[:] = 0
    np.random.shuffle(order)
    for i in order:
        if np.random.random() >= 0.5:
            continue
        j = _neighbour(i, n)
        gi, gj = GIVE[t[i]], GIVE[t[j]]
        pay[i] += b * gj - c * gi
        pay[j] += b * gi - c * gj
        cnt[i] += 1
        cnt[j] += 1
        if who == NEIGHBOUR:
            j = _neighbour(i, n)
        elif who == ANYONE:
            j = np.random.randint(0, N - 1)
            j += j >= i
        if t[i] != t[j]:
            ti, tj = t[i], t[j]
            if np.random.random() < T * w[i] / (LEVELS - 1):
                t[i] = tj
            if np.random.random() < T * w[j] / (LEVELS - 1):
                t[j] = ti
    s = 0.0
    for i in range(N):
        pay[i] = 1.0 + (pay[i] / cnt[i] if cnt[i] else 0.0)
        s += pay[i]
    if not local:
        cum = np.cumsum(pay)
    for i in range(N):
        if local:
            r, k = i // n, i % n
            x = 0.0
            for y in range(max(r - 1, 0), min(r + 2, n)):
                for z in range(max(k - 1, 0), min(k + 2, n)):
                    x += pay[y * n + z]
            x *= np.random.random()
            a = i
            for y in range(max(r - 1, 0), min(r + 2, n)):
                for z in range(max(k - 1, 0), min(k + 2, n)):
                    if x >= 0:
                        a = y * n + z
                        x -= pay[a]
        else:
            a = min(np.searchsorted(cum, np.random.random() * cum[-1]), N - 1)
        t2[i], w2[i] = t[a], w[a]
        if mu_t > 0 and np.random.random() < mu_t:
            t2[i] = np.random.randint(0, 3)
        if mu_w > 0 and np.random.random() < mu_w:
            w2[i] = np.random.randint(0, LEVELS)


@njit(cache=True)
def long_run(seed, n, b, c, T, who, local, mu_t, mu_w, t0, w0, generations, every):
    """From everybody type t0 and level w0. Rows: mean help, share D, mean w, share w = 0, mean w of D, of C."""
    np.random.seed(seed)
    N = n * n
    t, w = np.full(N, t0, np.int8), np.full(N, w0, np.int8)
    t2, w2, pay, cnt, order = t.copy(), w.copy(), np.zeros(N), np.zeros(N, np.int64), np.arange(N)
    out = np.zeros((generations // every, 6))
    for g in range(generations):
        _generation(t, w, t2, w2, pay, cnt, order, n, b, c, T, who, local, mu_t, mu_w)
        t, t2, w, w2 = t2, t, w2, w
        row = out[g // every]
        sw = np.zeros(4)
        ct = np.zeros(4)
        zero = 0
        for i in range(N):
            ct[t[i]] += 1
            sw[t[i]] += w[i] / (LEVELS - 1)
            zero += w[i] == 0
        row[0] += (ct[1] * .5 + ct[2]) / N / every
        row[1] += ct[0] / N / every
        row[2] += sw.sum() / N / every
        row[3] += zero / N / every
        row[4] += (sw[0] / ct[0] if ct[0] else 0.0) / every
        row[5] += (sw[2] / ct[2] if ct[2] else 0.0) / every
    return out


@njit(cache=True)
def final_state(seed, n, b, c, T, who, local, mu_t, mu_w, t0, w0, generations):
    """Types and levels at the end of a long run (residents for the single-cheater trials)."""
    np.random.seed(seed)
    N = n * n
    t, w = np.full(N, t0, np.int8), np.full(N, w0, np.int8)
    t2, w2, pay, cnt, order = t.copy(), w.copy(), np.zeros(N), np.zeros(N, np.int64), np.arange(N)
    for g in range(generations):
        _generation(t, w, t2, w2, pay, cnt, order, n, b, c, T, who, local, mu_t, mu_w)
        t, t2, w, w2 = t2, t, w2, w
    return t, w


@njit(cache=True)
def invade(seed, n, b, c, T, who, local, t_res, w_res, founder, level, trials, generations, marks):
    """Trials with one newcomer among the residents, without mutation. level -1: it keeps the level of its site.

    Returns per trial the carriers of the newcomer's type at each mark, and last its fate: 0 gone, 1 everybody,
    2 undecided after `generations`.
    """
    np.random.seed(seed)
    N = n * n
    pay, cnt, order = np.zeros(N), np.zeros(N, np.int64), np.arange(N)
    out = np.zeros((trials, len(marks) + 1), np.int64)
    t2, w2 = np.empty(N, np.int8), np.empty(N, np.int8)
    for k in range(trials):
        t, w = t_res.copy(), w_res.copy()
        i = np.random.randint(0, N)
        t[i] = founder
        if level >= 0:
            w[i] = level
        out[k, -1] = 2
        for g in range(1, generations + 1):
            _generation(t, w, t2, w2, pay, cnt, order, n, b, c, T, who, local, 0.0, 0.0)
            t, t2, w, w2 = t2, t, w2, w
            m = 0
            for x in t:
                m += x == founder
            for q in range(len(marks)):
                if g == marks[q] or (m == N and g < marks[q]):
                    out[k, q] = m
            if m == 0 or m == N:
                out[k, -1] = m == N
                break
    return out
