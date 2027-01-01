"""Cohen, Lewin-Epstein, Feldman & Ram (2021), Proc. R. Soc. B 288:20203162, rebuilt from the paper's equations.

A = cooperator, B = defector. Each generation every juvenile
  1. plays a donation game with one partner (a cooperator pays c, its partner gains b),
  2. may copy a type ("horizontal transmission"): with probability alpha from that same partner, otherwise from a
     random individual. A model of type A is copied with probability T_A, a model of type B with T_B,
  3. reproduces in proportion to its fitness (1 + payoff). A child takes its parent's type with probability v,
     otherwise the type of a random adult.

The lattice version follows the order of events of the authors' published script; the code here is our own.
"""
import numpy as np
from numba import njit


# ---------- infinite population, equations 2.2-2.5 ----------

def adults(p, TA, TB):
    """Cooperators after copying (2.3); p = cooperators among juveniles."""
    return p * p * (TB - TA) + p * (1 + TA - TB)


def parents(p, b, c, TA, TB, alpha):
    """Cooperators among parents, adults weighted by fitness (2.4), added up over own type x partner type."""
    q = 1 - p
    lose = 1 - TB * q          # a cooperator copying a random individual stays one
    gain = TA * p              # a defector copying a random individual becomes a cooperator
    a, r = alpha, 1 - alpha
    s = (p * p * (1 + b - c) * (a + r * lose)
         + p * q * (1 - c) * (a * (1 - TB) + r * lose)
         + q * p * (1 + b) * (a * TA + r * gain)
         + q * q * r * gain)
    return s / (1 + p * (b - c))


def step(p, b, c, TA, TB, alpha, v):
    """One generation (2.2)."""
    return v * parents(p, b, c, TA, TB, alpha) + (1 - v) * adults(p, TA, TB)


# ---------- thresholds as printed in the paper ----------

# Not meant for settings exactly on a threshold (the registered check stays 0.005 away from them).

def gamma1(b, TA, TB, alpha, v):
    return (b * v * alpha * TA + TA - TB) / (v * (1 - TB))


def gamma2(b, TA, TB, alpha, v):
    return (b * v * alpha * TB + (1 + b) * (TA - TB)) / (v * (1 - TB) + (1 - v) * (TA - TB))


def v_hat(TA, TB):
    return (TB - TA) / (1 - TA)


def p_star(b, c, TA, TB, alpha, v):
    return ((alpha * b * v * TA - c * v * (1 - TB) + TA - TB)
            / ((c * (1 - v) - b * (1 - alpha * v)) * (TA - TB)))


def a1(b, c, TA, TB, v, sign=-1):
    """Copying threshold (3.7). The paper prints 1+b-c (sign=-1); one of the authors' notebooks has 1+b+c."""
    return (c * v * (1 - TA) - (TA - TB) * (1 + b + sign * c)) / (b * v * TB)


def a2(b, c, TA, TB, v):
    return (c * v * (1 - TB) - (TA - TB)) / (b * v * TA)


def regime(b, c, TA, TB, alpha, v, printed=False):
    """Result 3.1: 'C' and 'D' fixation, 'P' stable mixture, 'U' either type wins depending on the start.

    The paper's text leaves out one case: T_A < T_B, v < v_hat and c > gamma2, where the denominator of gamma2 is
    negative and cooperation fixes. The authors' figure notebook does name it. printed=True gives the text's rule.
    """
    g1, g2 = gamma1(b, TA, TB, alpha, v), gamma2(b, TA, TB, alpha, v)
    if TA >= TB:
        return 'C' if c < g1 else ('D' if c > g2 else 'U')
    if c > g1:
        return 'D'
    if v > v_hat(TA, TB):
        return 'C' if c < g2 else 'P'
    return 'P' if printed or c < g2 else 'C'


def regime_from_recursion(b, c, TA, TB, alpha, v, eps=1e-7):
    """The same four outcomes read from the recursion alone: does each type increase when rare?"""
    up_low = step(eps, b, c, TA, TB, alpha, v) > eps
    up_high = step(1 - eps, b, c, TA, TB, alpha, v) > 1 - eps
    return {(True, True): 'C', (False, False): 'D', (True, False): 'P', (False, True): 'U'}[up_low, up_high]


# ---------- gene for copying one's partner (Result 3.4, v = 1) ----------

@njit(cache=True)
def modifier_step(x, b, c, TA, TB, al1, al2):
    """x = (A with al1, B with al1, A with al2, B with al2). Type is inherited (v = 1), and so is alpha."""
    p = x[0] + x[2]
    q = 1 - p
    out = np.empty(4)
    for k, al in ((0, al1), (2, al2)):
        A, B = x[k], x[k + 1]
        stay, gain = 1 - TB * q, TA * p
        fAA, fAB, fBA, fBB = A * p * (1 + b - c), A * q * (1 - c), B * p * (1 + b), B * q
        newA = (fAA * (al + (1 - al) * stay) + fAB * (al * (1 - TB) + (1 - al) * stay)
                + fBA * (al * TA + (1 - al) * gain) + fBB * (1 - al) * gain)
        out[k], out[k + 1] = newA, fAA + fAB + fBA + fBB - newA
    return out / out.sum()


def modifier_growth(b, c, TA, TB, al1, al2, h=1e-3):
    """Growth per generation of a rare al2 in a stable mixture of al1 (largest eigenvalue).

    The cooperators stay at p*, so the map is exactly linear in the rare types and h needs no limit."""
    p = p_star(b, c, TA, TB, al1, 1.0)
    base = np.array([p, 1 - p, 0.0, 0.0])
    M = np.empty((2, 2))
    for j in range(2):
        d = np.zeros(4)
        d[2 + j] = h
        d[j] = -h              # keeps the sum at 1 and the cooperators at p*
        M[:, j] = modifier_step(base + d, b, c, TA, TB, al1, al2)[2:] / h
    return np.linalg.eigvals(M).real.max()


# ---------- lattice ----------

@njit(cache=True)
def _neighbour(i, n):
    """Random one of the up to eight neighbours; no wrap-around."""
    r, k = i // n, i % n
    while True:
        m = np.random.randint(0, 8)
        if m >= 4:
            m += 1
        y, x = r + m // 3 - 1, k + m % 3 - 1
        if 0 <= y < n and 0 <= x < n:
            return y * n + x


@njit(cache=True)
def _interactions(t, pay, cnt, order, n, b, c, TA, TB, prob):
    pay[:] = 0.0
    cnt[:] = 0
    np.random.shuffle(order)
    for i in order:
        if np.random.random() >= prob:
            continue
        j = _neighbour(i, n)                     # the game
        pay[i] += b * t[j] - c * t[i]
        pay[j] += b * t[i] - c * t[j]
        cnt[i] += 1
        cnt[j] += 1
        j = _neighbour(i, n)                     # copying, with a newly drawn neighbour
        if t[i] != t[j]:
            A, B = (i, j) if t[i] == 1 else (j, i)
            if np.random.random() < TB:
                t[A] = 0
            if np.random.random() < TA:
                t[B] = 1
    for i in range(t.size):
        pay[i] = 1.0 + (pay[i] / cnt[i] if cnt[i] else 0.0)


@njit(cache=True)
def _select(t, new, w, n, local):
    if not local:
        # n*n independent draws from the whole population: each is a cooperator with the same chance
        sa = 0.0
        s = 0.0
        for i in range(t.size):
            s += w[i]
            sa += w[i] * t[i]
        q = sa / s
        for i in range(t.size):
            new[i] = np.random.random() < q
        return
    for r in range(n):
        for k in range(n):
            sa = 0.0
            s = 0.0
            for y in range(max(r - 1, 0), min(r + 2, n)):
                for x in range(max(k - 1, 0), min(k + 2, n)):
                    s += w[y * n + x]
                    sa += w[y * n + x] * t[y * n + x]
            new[r * n + k] = np.random.random() < sa / s


@njit(cache=True)
def lattice_run(seed, n, b, c, TA, TB, generations, local, start, prob=0.5):
    """Cooperators after each generation, up to fixation. Returns the series (index 0 = start) and its length."""
    np.random.seed(seed)
    t = np.empty(n * n, np.int8)
    for i in range(n * n):
        t[i] = np.random.random() < start
    new = t.copy()
    pay = np.zeros(n * n)
    cnt = np.zeros(n * n, np.int64)
    order = np.arange(n * n)
    f = np.empty(generations + 1)
    f[0] = t.mean()
    for g in range(1, generations + 1):
        _interactions(t, pay, cnt, order, n, b, c, TA, TB, prob)
        _select(t, new, pay, n, local)
        t, new = new, t
        f[g] = t.mean()
        if f[g] == 0.0 or f[g] == 1.0:
            return f[:g + 1]
    return f


@njit(cache=True)
def one_generation(seed, types, n, b, c, TA, TB, local, prob=0.5):
    """One generation from a given layout (for the comparison with the authors' script)."""
    np.random.seed(seed)
    t = types.copy()
    new = t.copy()
    pay = np.zeros(n * n)
    cnt = np.zeros(n * n, np.int64)
    _interactions(t, pay, cnt, np.arange(n * n), n, b, c, TA, TB, prob)
    after_copying, mean_w = t.mean(), pay.mean()
    _select(t, new, pay, n, local)
    return after_copying, mean_w, new.mean()
