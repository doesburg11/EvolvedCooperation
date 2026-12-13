"""Joint harvest by pairs whose work may depend on the partner's last act: finite populations (registered in PREREG.md).

Everybody inherits how hard to work, what counts as work by a partner, and what to do at the start, after work and after
slack. All of it mutates. Incomes are exact expectations; only parents and mutations are drawn at random.

    .conda/bin/python -m ecological_models.joint_harvest_reciprocity.screen --out <dir> [--workers 28]
"""
from __future__ import annotations

import argparse
import itertools
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from numba import njit

# ---- registered settings (PREREG.md) ----
STEEP = (2, 3, 4)  # k
NEED = (0.75, 1.0, 1.25, 1.5)  # h: summed effort for half the harvest
COST = tuple(float(c) for c in np.round(np.arange(0.1, 0.501, 0.025), 3))  # full effort, as a share of the patch's food
ROUNDS = (2, 5, 20)  # expected rounds a pair stays together
ERROR = (0.02, 0.1)  # chance that intended work fails
VARIANTS = tuple(itertools.product(("step", "any"), (0.0, 0.5)))  # mutation; income from elsewhere
M = 11
LEVEL = np.round(np.linspace(0, 1, M), 1)
N, MU = 200, 0.01
GENERATIONS = 50_000  # the last half is judged
SEEDS, NEED_SEEDS = 10, 8
TEMPT, MIN_INCOME = 1.05, 0.02
KEPT, LOST = 0.75, 0.5  # mean realized effort, as a share of e*
SLACK = 0.75  # a slacker realizes at most this share of the population's mean effort
CHECKS, STEADY = 25, 0.9  # moments in the judged half at which every possible slacker is tried; share that must hold
PASS_SHARE = 0.20
FLOOR = 1e-9
SEED = 20_261_213
FORGIVE = np.array([0.0, 1 / 3, 2 / 3, 1.0])
# a type: effort level, demand level (0: everything counts as work), work at the start, after work, forgiveness level
TRAITS = np.array([M, M, 2, 2, 4])


def pair_payoffs(k, h, c):
    """pay[i, j]: income per round of effort i with a partner of effort j. The food is split equally."""
    total = LEVEL[:, None] + LEVEL[None, :]
    return total**k / (total**k + h**k) / 2 - c * LEVEL[:, None]


def best_effort(pay) -> int:
    return int(np.argmax(np.diag(pay)))


def idling_tempts(pay, e) -> bool:
    """Idling with a partner who works e earns at least 5% more than working, hurts the partner, and two idlers earn
    less than two workers."""
    w = pay[e, e]
    return bool(w >= MIN_INCOME and pay[0, e] >= TEMPT * w and pay[e, 0] < w and pay[0, 0] < w)


def settings() -> list[tuple]:
    out = []
    for k, h, c in itertools.product(STEEP, NEED, range(len(COST))):
        pay = pair_payoffs(k, h, COST[c])
        if idling_tempts(pay, best_effort(pay)):
            out.append((k, h, c))
    return out


def ecologies() -> list[tuple]:
    return [(*s, r, e) for s in settings() for r in ROUNDS for e in ERROR]


# ---- exact incomes ----
@njit(cache=True)
def solve4(A, b):
    """Gaussian elimination, diagonally dominant systems (no pivoting needed)."""
    A, b = A.copy(), b.copy()
    for i in range(4):
        for r in range(i + 1, 4):
            f = A[r, i] / A[i, i]
            for q in range(i, 4):
                A[r, q] -= f * A[i, q]
            b[r] -= f * b[i]
    for i in range(3, -1, -1):
        for q in range(i + 1, 4):
            b[i] -= A[i, q] * b[q]
        b[i] /= A[i, i]
    return b


@njit(cache=True)
def response(t, seen, forgive):
    """Chance that type t intends to work after seeing this effort level."""
    return float(t[3]) if seen >= t[1] else forgive[t[4]]


@njit(cache=True)
def pair(s, t, pay, stay, error, forgive):
    """Mean income of s and mean chance that s and t carry out their work, per round of a partnership of s and t."""
    ok = 1 - error
    A, b = np.zeros((4, 4)), np.zeros(4)
    for q in range(4):  # last round: s worked (bit 1), t worked (bit 0)
        ws, wt = q >> 1, q & 1
        ps = ok * response(s, t[0] * wt, forgive)
        pt = ok * response(t, s[0] * ws, forgive)
        for n in range(4):
            A[n, q] = -stay * (ps if n >> 1 else 1 - ps) * (pt if n & 1 else 1 - pt)
        A[q, q] += 1
        ps, pt = ok * s[2], ok * t[2]
        b[q] = (1 - stay) * (ps if ws else 1 - ps) * (pt if wt else 1 - pt)
    v = solve4(A, b)
    income = 0.0
    for q in range(4):
        income += v[q] * pay[s[0] * (q >> 1), t[0] * (q & 1)]
    return income, v[2] + v[3]


@njit(cache=True)
def with_memory(types, counts, pay, stay, error, forgive):
    """Mean income and realized effort (as a level) of each type present, partners drawn at random from the others."""
    m = types.shape[0]
    n = counts.sum()
    income, effort = np.zeros(m), np.zeros(m)
    for a in range(m):
        for b in range(m):
            others = counts[b] - (a == b)
            if others > 0:
                got, work = pair(types[a], types[b], pay, stay, error, forgive)
                income[a] += got * others / (n - 1)
                effort[a] += work * types[a, 0] * others / (n - 1)
    return income, effort


@njit(cache=True)
def shuffled(types, counts, pay, stay, error, forgive):
    """The same when everybody responds to the last act of a random other member of the population instead of the
    partner's. Acts of different individuals in a round are treated as independent."""
    m = types.shape[0]
    n = counts.sum()
    income, effort = np.zeros(m), np.zeros(m)
    work = np.empty(m)
    for a in range(m):
        work[a] = (1 - error) * types[a, 2]
    weight = 1 - stay
    levels = pay.shape[0]
    while weight > 1e-6 * (1 - stay):
        hist = np.zeros(levels)  # expected number of individuals by realized effort
        for a in range(m):
            hist[types[a, 0]] += counts[a] * work[a]
            hist[0] += counts[a] * (1 - work[a])
        new = np.empty(m)
        for a in range(m):
            t = types[a]
            will = got = idle = 0.0
            for q in range(levels):
                h = hist[q] - (work[a] if q == t[0] else 0.0) - ((1 - work[a]) if q == 0 else 0.0)
                h /= n - 1
                got += h * pay[t[0], q]
                idle += h * pay[0, q]
                will += h * response(t, q, forgive)
            income[a] += weight * (work[a] * got + (1 - work[a]) * idle)
            effort[a] += weight * work[a] * t[0]
            new[a] = (1 - error) * will
        work = new
        weight *= stay
    return income, effort


@njit(cache=True)
def slackers_lose(types, counts, income, effort, pay, stay, error, forgive, traits, slack):
    """Would a single newcomer of any of the 1,936 types that realizes at most `slack` of the mean effort earn less than the
    population does on average? Counts the types tried and those that would not lose."""
    n = counts.sum()
    mean_income, mean_effort = (income * counts).sum() / n, (effort * counts).sum() / n
    tried = gain = 0
    t = np.empty(5, np.int64)
    for code in range(traits[0] * traits[1] * traits[2] * traits[3] * traits[4]):
        r = code
        for q in range(5):
            t[q] = r % traits[q]
            r //= traits[q]
        got = work = 0.0
        for b in range(types.shape[0]):
            x, w = pair(t, types[b], pay, stay, error, forgive)
            got += x * counts[b] / n
            work += w * t[0] * counts[b] / n
        if work <= slack * mean_effort:
            tried += 1
            gain += got >= mean_income
    return tried, gain


# ---- evolution ----
@njit(cache=True)
def group(pop):
    """Types present and their counts."""
    m = 0
    types, counts = np.empty_like(pop), np.zeros(pop.shape[0], np.int64)
    of = np.empty(pop.shape[0], np.int64)
    for i in range(pop.shape[0]):
        for a in range(m):
            if (types[a] == pop[i]).all():
                break
        else:
            a = m
            types[m] = pop[i]
            m += 1
        counts[a] += 1
        of[i] = a
    return types[:m], counts[:m], of


@njit(cache=True)
def evolve(pop, pay, stay, error, base, any_level, memory, generations, keep, checks, slack, tempt, seed, traits, forgive, mu,
           floor):
    """Births in proportion to base + income; a child differs in one trait with chance mu. Judged over the last half:
    mean effort, share of generations with a mean effort of at least `keep`, mean effort in each tenth of the run, mean
    forgiveness and demand; and at `checks` moments whether every slacker would lose (memory only) and whether idling
    tempts at the level of effort people show."""
    np.random.seed(seed)
    n = pop.shape[0]
    pop = pop.copy()
    tenths = np.zeros(10)
    total = steady = forg = dem = 0.0
    lose, tempts = np.zeros(checks, np.int64), np.zeros(checks, np.int64)
    half = generations // 2
    for g in range(generations):
        types, counts, of = group(pop)
        if memory:
            income, effort = with_memory(types, counts, pay, stay, error, forgive)
        else:
            income, effort = shuffled(types, counts, pay, stay, error, forgive)
        mean = (effort * counts).sum() / n
        tenths[g * 10 // generations] += mean
        if g >= half:
            total += mean
            steady += mean >= keep
            every = (generations - half) // checks
            c = (g - half) // every
            if (g - half) % every == every - 1 and c < checks:
                m = min(int(mean / (1 - error) + 0.5), pay.shape[0] - 1)
                w = pay[m, m]
                tempts[c] = w >= MIN_INCOME and pay[0, m] >= tempt * w and pay[m, 0] < w and pay[0, 0] < w
                if memory:
                    lose[c] = slackers_lose(types, counts, income, effort, pay, stay, error, forgive, traits, slack)[1] == 0
            for a in range(types.shape[0]):
                forg += forgive[types[a, 4]] * counts[a] / n
                dem += types[a, 1] * counts[a] / n
        fit = np.empty(types.shape[0])
        for a in range(types.shape[0]):
            fit[a] = counts[a] * max(floor, base + income[a])
        cum = np.cumsum(fit)
        new = np.empty_like(pop)
        for i in range(n):
            a = min(np.searchsorted(cum, np.random.random() * cum[-1], side="right"), types.shape[0] - 1)
            new[i] = types[a]
            if np.random.random() < mu:
                q = np.random.randint(0, traits.shape[0])
                if any_level or traits[q] == 2:
                    v = np.random.randint(0, traits[q] - 1)
                    new[i, q] = v + (v >= new[i, q])
                else:
                    v = new[i, q] + (1 if np.random.random() < 0.5 else -1)
                    if v < 0 or v >= traits[q]:  # at the edge: the only neighbour
                        v = 1 if v < 0 else traits[q] - 2
                    new[i, q] = v
        pop = new
    k = generations - half
    return pop, total / k, steady / k, tenths / (generations / 10), forg / k, dem / k, lose.mean(), tempts.mean(), mean


def seed_of(eco, variant, arm, b) -> int:
    k, h, c, r, e = eco
    key = [SEED, STEEP.index(k), NEED.index(h), c, ROUNDS.index(r), ERROR.index(e), variant, arm, b]
    return int(np.random.SeedSequence(key).generate_state(1)[0])


def run_one(task) -> dict:
    """The three runs of one ecology, variant and seed."""
    eco, v, b = task
    k, h, c, rounds, error = eco
    kernel, base = VARIANTS[v]
    pay = pair_payoffs(k, h, COST[c])
    e = best_effort(pay)
    worker = np.tile(np.array([e, e, 1, 1, 1]), (N, 1))  # works e*, demands e*, forgives 1 in 3
    out = {"eco": list(eco), "v": v, "b": b, "best": e}
    low = 0
    for arm, name in enumerate(("memory", "shuffled", "rare")):
        # "rare": nobody responds to anybody; all work at the (rounded) effort that run 2 ended with
        pop = np.tile(np.array([low, 0, 1, 1, 1]), (N, 1)) if name == "rare" else worker
        o = evolve(pop, pay, 1 - 1 / rounds, error, base, kernel == "any", name != "shuffled", GENERATIONS, KEPT * e,
                   CHECKS, SLACK, TEMPT, seed_of(eco, v, arm, b), TRAITS, FORGIVE, MU, FLOOR)
        out[name] = {"effort": o[1] / e, "steady": o[2], "tenths": [round(x / e, 4) for x in o[3]], "forgive": o[4],
                     "demand": o[5] / e, "lose": o[6], "tempts": o[7]}
        if name == "shuffled":
            low = min(int(o[8] / (1 - error) + 0.5), M - 1)
            out["start"] = low / e
    return out


# ---- verdict ----
def kept(r) -> bool:
    """Work stays high nearly all the time, and at nearly all checks idling tempts and yet every slacker would lose."""
    return r["steady"] >= STEADY and r["lose"] >= STEADY and r["tempts"] >= STEADY


def spread_from_rare(x) -> bool:
    return x["start"] <= LOST and kept(x["rare"])


def judge(results) -> dict:
    cell: dict = {}
    for r in results:
        cell.setdefault((tuple(r["eco"]), r["v"]), []).append(r)
    ecos = ecologies()
    rows, good, spread = [], {}, {}
    for eco in ecos:
        per = []
        for v in range(len(VARIANTS)):
            x = cell[eco, v]
            if sorted(q["b"] for q in x) != list(range(SEEDS)):
                raise ValueError(f"incomplete: {eco} {v}")
            n = {"kept": sum(kept(q["memory"]) for q in x), "lost": sum(q["shuffled"]["effort"] <= LOST for q in x),
                 "rare": sum(map(spread_from_rare, x)), "low_start": sum(q["start"] <= LOST for q in x),
                 **{f"memory_{f}": sum(q["memory"][f] >= STEADY for q in x) for f in ("steady", "lose", "tempts")},
                 "memory_effort": float(np.mean([q["memory"]["effort"] for q in x])),
                 "shuffled_effort": float(np.mean([q["shuffled"]["effort"] for q in x])),
                 "rare_effort": float(np.mean([q["rare"]["effort"] for q in x])),
                 "forgive": float(np.mean([q["memory"]["forgive"] for q in x]))}
            n["good"] = n["kept"] >= NEED_SEEDS and n["lost"] >= NEED_SEEDS
            n["spreads"] = n["good"] and n["rare"] >= NEED_SEEDS
            per.append(n)
        good[eco], spread[eco] = all(n["good"] for n in per), all(n["spreads"] for n in per)
        rows.append({"eco": list(eco), "variants": per, "good": good[eco], "spreads": spread[eco]})

    def robust(which):
        return [e for e in ecos if which[e] and all(which.get((e[0], e[1], e[2] + d, *e[3:]), False) for d in (-1, 1))]

    a, b = robust(good), robust(spread)
    need = int(np.ceil(PASS_SHARE * len(ecos)))
    return {
        "ecologies": len(ecos), "needed": need, "good": sum(good.values()), "robust": len(a),
        "outcome": "PASSED" if len(a) >= need else "NOT PASSED",
        "spreads": sum(spread.values()), "spreads_robust": len(b), "level1_on_paper": len(b) >= need,
        "robust_list": [list(x) for x in a],
        "by_variant": [{"variant": list(VARIANTS[v]), **{q: sum(r["variants"][v][q] for r in rows) for q in ("good", "spreads")},
                        "kept": sum(r["variants"][v]["kept"] >= NEED_SEEDS for r in rows),
                        "lost": sum(r["variants"][v]["lost"] >= NEED_SEEDS for r in rows)} for v in range(len(VARIANTS))],
        "by_rounds_error": {f"{r}_{e}": sum(good[x] for x in ecos if x[3:] == (r, e)) for r in ROUNDS for e in ERROR},
    }, rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=28)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    todo = [(eco, v, b) for eco in ecologies() for v in range(len(VARIANTS)) for b in range(SEEDS)]
    order = np.random.default_rng(1).permutation(len(todo))
    results, t0 = [], time.time()
    with ProcessPoolExecutor(a.workers) as pool, (a.out / "results.jsonl").open("w") as f:
        for n, job in enumerate(as_completed([pool.submit(run_one, todo[i]) for i in order]), 1):
            try:
                x = job.result()
            except BaseException:
                pool.shutdown(wait=False, cancel_futures=True)
                raise
            results.append(x)
            f.write(json.dumps(x) + "\n")
            if n % 500 == 0:
                f.flush()
                print(f"{n}/{len(todo)} tasks, {(time.time() - t0) / 60:.1f} min", flush=True)
    v, rows = judge(results)
    (a.out / "verdict.json").write_text(json.dumps(v, indent=1))
    (a.out / "rows.json").write_text(json.dumps(rows))
    print("done", v["outcome"], v["robust"], "of", v["needed"], "needed")


if __name__ == "__main__":
    main()
