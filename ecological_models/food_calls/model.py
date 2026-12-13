"""Food calls, rebuilt after the reduced model of Torney, Berdahl & Couzin (2011). Rules R1-R10 in PREREG.md.

A unit square with wrap-around holds one round food patch that jumps to a random place every `patch_life`
time units. Foragers move at constant speed and cannot stop. A forager that enters the patch decides once per
visit, with probability q, to call; foragers outside the patch that hear a call head for the callers (or, in
the control, for a random place). Calling costs a share of the caller's intake. Generations do not overlap;
offspring pick a parent in proportion to the food it took up.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from numba import njit


@dataclass(frozen=True)
class Params:
    n: int = 512  # R2
    radius: float = 0.05  # R1: patch radius R
    patch_life: float = 1.0  # R1: T
    speed: float = 1.0  # R2
    dt: float = 0.01  # R2
    turn_sd: float = 0.2  # R3: sd of the heading change per step (2 per square root of time)
    hear_factor: float = 3.0  # R6: hearing range = hear_factor * radius
    max_heard: int = 32  # R6: at most this many callers are heard per step
    cost: float = 0.10  # R7: k
    gen_time: float = 16.0  # R8
    directed: bool = True  # False = control: a call points to a random place
    newborn_at_parent: bool = False  # R9 variant
    mu: float = 0.0  # R10: mutation probability per birth
    mut_small_share: float = 0.8  # R10
    mut_sd: float = 0.05  # R10

    @property
    def steps(self) -> int:
        return int(round(self.gen_time / self.dt))

    @property
    def life_steps(self) -> int:
        return int(round(self.patch_life / self.dt))

    @property
    def hear_range(self) -> float:
        return self.hear_factor * self.radius

    @property
    def patch_share(self) -> float:
        """Share of the square covered by the patch: the uptake share of a forager that ignores everybody."""
        return math.pi * self.radius**2


@njit(cache=True)
def _wrap(d):
    """Shortest signed difference on the unit circle."""
    if d > 0.5:
        return d - 1.0
    if d < -0.5:
        return d + 1.0
    return d


@njit(cache=True)
def _heard_direction(xi, yi, cx, cy, m, h2):
    """R6: sum of the unit vectors from (xi, yi) toward the first `m` callers that lie within hearing range
    (squared range `h2`), and whether any was heard."""
    sx = 0.0
    sy = 0.0
    heard = False
    for a in range(m):
        dx = _wrap(cx[a] - xi)
        dy = _wrap(cy[a] - yi)
        d2 = dx * dx + dy * dy
        if d2 <= h2 and d2 > 0.0:
            d = math.sqrt(d2)
            sx += dx / d
            sy += dy / d
            heard = True
    return heard, sx, sy


@njit(cache=True)
def _forage(q, x, y, patches, seed, radius, life_steps, steps, speed, dt, turn_sd, hear_range, max_heard, cost,
            directed):
    """One generation of foraging (R1-R7). `patches` holds the patch centre of each patch life in turn. Returns
    food taken up (fitness), time in the patch, time calling, and the final positions. `x` and `y` are not
    changed."""
    np.random.seed(seed)
    n = q.shape[0]
    x = x.copy()
    y = y.copy()
    theta = np.random.random(n) * 2.0 * np.pi  # R9: random headings
    inside = np.zeros(n, dtype=np.bool_)
    calling = np.zeros(n, dtype=np.bool_)
    hearing = np.zeros(n, dtype=np.bool_)
    tx = np.zeros(n)
    ty = np.zeros(n)
    food = np.zeros(n)
    in_time = np.zeros(n)
    call_time = np.zeros(n)
    idx = np.empty(n, dtype=np.int64)
    cx = np.empty(max_heard)
    cy = np.empty(max_heard)
    r2 = radius * radius
    h2 = hear_range * hear_range
    step_len = speed * dt
    px = 0.0
    py = 0.0
    for s in range(steps):
        if s % life_steps == 0:  # R1: the patch jumps; visits end, foragers already inside start a visit
            px = patches[s // life_steps, 0]
            py = patches[s // life_steps, 1]
            for i in range(n):
                dx = _wrap(x[i] - px)
                dy = _wrap(y[i] - py)
                now = dx * dx + dy * dy < r2
                inside[i] = now
                calling[i] = now and np.random.random() < q[i]
        # R6: the callers heard in this step (at most max_heard, drawn at random), at their current places
        m = 0
        for i in range(n):
            if calling[i]:
                idx[m] = i
                m += 1
        if m > max_heard:
            for a in range(max_heard):  # partial shuffle
                b = a + int(np.random.random() * (m - a))
                tmp = idx[a]
                idx[a] = idx[b]
                idx[b] = tmp
            m = max_heard
        for a in range(m):
            cx[a] = x[idx[a]]
            cy[a] = y[idx[a]]
        for i in range(n):
            heard = False
            if m > 0 and not inside[i]:
                heard, sx, sy = _heard_direction(x[i], y[i], cx, cy, m, h2)
                if heard:
                    if directed:
                        if sx != 0.0 or sy != 0.0:
                            theta[i] = math.atan2(sy, sx)
                    else:  # control: head for a random place for as long as a call is heard
                        if not hearing[i]:
                            tx[i] = np.random.random()
                            ty[i] = np.random.random()
                        dx = _wrap(tx[i] - x[i])
                        dy = _wrap(ty[i] - y[i])
                        if dx != 0.0 or dy != 0.0:
                            theta[i] = math.atan2(dy, dx)
            hearing[i] = heard
            theta[i] += turn_sd * np.random.standard_normal()  # R3
            x[i] = (x[i] + step_len * math.cos(theta[i])) % 1.0
            y[i] = (y[i] + step_len * math.sin(theta[i])) % 1.0
        for i in range(n):  # R4, R5, R7
            dx = _wrap(x[i] - px)
            dy = _wrap(y[i] - py)
            now = dx * dx + dy * dy < r2
            if now:
                if not inside[i]:
                    calling[i] = np.random.random() < q[i]
                in_time[i] += dt
                if calling[i]:
                    food[i] += dt * (1.0 - cost)
                    call_time[i] += dt
                else:
                    food[i] += dt
            else:
                calling[i] = False
            inside[i] = now
    return food, in_time, call_time, x, y


def forage(p: Params, q: np.ndarray, x: np.ndarray, y: np.ndarray, seed: int):
    """One generation of foraging for traits `q` from start positions `x`, `y`. The patch places are drawn
    here (R1: uniformly at random, one per patch life)."""
    rng = np.random.default_rng(seed)
    lives = -(-p.steps // p.life_steps)
    patches = rng.random((lives, 2))
    return _forage(np.ascontiguousarray(q, dtype=np.float64), np.ascontiguousarray(x, dtype=np.float64),
                   np.ascontiguousarray(y, dtype=np.float64), patches, _sub_seed(rng), p.radius, p.life_steps,
                   p.steps, p.speed, p.dt, p.turn_sd, p.hear_range, p.max_heard, p.cost, p.directed)


def random_places(rng: np.random.Generator, n: int) -> tuple[np.ndarray, np.ndarray]:
    return rng.random(n), rng.random(n)


def newborn_places(rng: np.random.Generator, p: Params, end_x: np.ndarray, end_y: np.ndarray,
                   parents: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """R9: newborns start at random places, or where their parent ended."""
    if p.newborn_at_parent:
        return end_x[parents].copy(), end_y[parents].copy()
    return random_places(rng, p.n)


def pick_parents(rng: np.random.Generator, food: np.ndarray) -> np.ndarray:
    """R8: each offspring picks a parent with probability proportional to the food it took up."""
    n = food.shape[0]
    total = food.sum()
    if total <= 0.0:
        return rng.integers(0, n, size=n)
    return rng.choice(n, size=n, p=food / total)


def mutate(rng: np.random.Generator, q: np.ndarray, p: Params) -> np.ndarray:
    """R10: small normal steps (kept in [0, 1]) or a jump to 0, 0.5 or 1."""
    if p.mu <= 0.0:
        return q
    q = q.copy()
    hit = np.flatnonzero(rng.random(q.shape[0]) < p.mu)
    for i in hit:
        if rng.random() < p.mut_small_share:
            q[i] = min(1.0, max(0.0, q[i] + rng.normal(0.0, p.mut_sd)))
        else:
            q[i] = (0.0, 0.5, 1.0)[int(rng.integers(0, 3))]
    return q


def _sub_seed(rng: np.random.Generator) -> int:
    return int(rng.integers(0, 2**31 - 1))


def evolve(p: Params, q0: np.ndarray, generations: int, seed: int, mark0: np.ndarray | None = None,
           stop_when_resolved: bool = False) -> dict:
    """Generations of foraging and reproduction (R8-R10).

    Per generation (before reproduction) it records the mean q, the sum of q, the share with q < 0.5 and the
    number of marked foragers. With `mark0`, marks are inherited; with `stop_when_resolved` the run ends when
    no marked forager is left or all are marked.
    """
    rng = np.random.default_rng(seed)
    n = p.n
    q = np.asarray(q0, dtype=np.float64).copy()
    assert q.shape == (n,)
    mark = np.zeros(n, dtype=np.bool_) if mark0 is None else np.asarray(mark0, dtype=np.bool_).copy()
    x, y = random_places(rng, n)
    mean_q, sum_q, low, marked = [], [], [], []
    done = 0
    for _ in range(generations):
        mean_q.append(float(q.mean()))
        sum_q.append(float(q.sum()))
        low.append(float((q < 0.5).mean()))
        marked.append(int(mark.sum()))
        food, _, _, fx, fy = forage(p, q, x, y, _sub_seed(rng))
        parents = pick_parents(rng, food)
        q = mutate(rng, q[parents], p)
        mark = mark[parents]
        x, y = newborn_places(rng, p, fx, fy, parents)
        done += 1
        if stop_when_resolved and (not mark.any() or mark.all()):
            break
    return {"mean_q": np.array(mean_q), "sum_q": np.array(sum_q), "low": np.array(low),
            "marked": np.array(marked), "generations": done, "final_q": q, "final_marked": int(mark.sum()),
            "final_x": x, "final_y": y}  # final_x, final_y: where the final population starts its next generation


def trial(p: Params, resident_q: float, mutant_q: float, horizon: int, seed: int) -> dict:
    """One marked mutant among residents (no mutation); outcome lost, fixed or present at the horizon."""
    assert p.mu == 0.0
    q0 = np.full(p.n, float(resident_q))
    q0[0] = float(mutant_q)
    mark0 = np.zeros(p.n, dtype=np.bool_)
    mark0[0] = True
    r = evolve(p, q0, horizon, seed, mark0=mark0, stop_when_resolved=True)
    k = r["final_marked"]
    outcome = "lost" if k == 0 else "fixed" if k == p.n else "present"
    return {"outcome": outcome, "generations": r["generations"], "final_marked": k}


def uptake_by_type(p: Params, n_callers: int, seed: int) -> dict:
    """One generation with `n_callers` callers (q = 1) and the rest never-callers (q = 0); time in the patch as a
    share of the generation, per type (A1)."""
    rng = np.random.default_rng(seed)
    q = np.zeros(p.n)
    q[:n_callers] = 1.0
    x, y = random_places(rng, p.n)
    _, in_time, _, _, _ = forage(p, q, x, y, _sub_seed(rng))
    share = in_time / p.gen_time
    return {"u_callers": float(share[:n_callers].mean()), "u_never": float(share[n_callers:].mean())}


def probe_gain(p: Params, q_pop: np.ndarray, generations: int, seed: int, x0: np.ndarray | None = None,
               y0: np.ndarray | None = None, n_probe: int = 4) -> dict:
    """Relative food of `n_probe` probes with q = 0 and `n_probe` with q = 1 that replace random foragers of
    the population `q_pop`, over `generations` single generations without selection.

    In each generation a probe's food is divided by the mean food of all foragers in that generation. Foragers
    start at random places, or at (`x0`, `y0`) in every generation when these are given. A generation in which
    nobody took up food is skipped and counted. g = (w0 - w1) / w1, NaN if w1 is 0.
    """
    assert (x0 is None) == (y0 is None)
    rng = np.random.default_rng(seed)
    q_pop = np.asarray(q_pop, dtype=np.float64)
    w0 = 0.0
    w1 = 0.0
    used = 0
    for _ in range(generations):
        q = q_pop.copy()
        who = rng.choice(p.n, size=2 * n_probe, replace=False)
        q[who[:n_probe]] = 0.0
        q[who[n_probe:]] = 1.0
        x, y = random_places(rng, p.n) if x0 is None else (x0, y0)
        food, _, _, _, _ = forage(p, q, x, y, _sub_seed(rng))
        mean = float(food.mean())
        if mean <= 0.0:
            continue
        w0 += float(food[who[:n_probe]].mean()) / mean
        w1 += float(food[who[n_probe:]].mean()) / mean
        used += 1
    if used:
        w0 /= used
        w1 /= used
    g = (w0 - w1) / w1 if w1 > 0.0 else float("nan")
    return {"w0": w0, "w1": w1, "g": g, "used": used, "skipped": generations - used}


def mean_food(p: Params, q_pop: np.ndarray, generations: int, seed: int) -> float:
    """Mean food per forager (after the cost `p.cost`), as a share of the generation, for the population `q_pop`
    placed at random, over `generations` generations without selection."""
    rng = np.random.default_rng(seed)
    q = np.asarray(q_pop, dtype=np.float64)
    assert q.shape == (p.n,)
    total = 0.0
    for _ in range(generations):
        x, y = random_places(rng, p.n)
        food, _, _, _, _ = forage(p, q, x, y, _sub_seed(rng))
        total += float(food.mean()) / p.gen_time
    return total / generations
