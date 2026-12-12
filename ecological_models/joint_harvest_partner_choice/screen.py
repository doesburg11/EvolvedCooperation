"""Joint harvest by pairs who may leave a slacking partner: a deterministic screen (registered in PREREG.md).

Everybody inherits an effort e and a demand a: after each shared harvest they leave a partner whose effort is below a.
Pairs also end by death and by chance. Singles look for a partner, and forage alone until they find one. Types change
in frequency by births in proportion to income, with mutation in both traits. No random numbers.

    .conda/bin/python -m ecological_models.joint_harvest_partner_choice.screen --out <dir> [--workers 6]
"""
from __future__ import annotations

import argparse
import itertools
import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from numba import njit

# ---- registered settings (PREREG.md) ----
STEEP = (2, 4, 8)  # k
NEED = (1.0, 1.5)  # h: summed effort for half the harvest
COST = (0.1, 0.15, 0.2, 0.25, 0.3, 0.35)  # full effort, as a share of the patch's food
SOLO = (0.0, 0.1)  # income of a single per round
LIFE = (10, 30, 100)  # expected lifetime in rounds
FIND = (1.0, 0.3, 0.1)  # chance per round that a single finds a partner
SPLIT = (0.0, 0.05)  # chance per round that a pair ends for another reason
MUTATION = (0.01, 0.003)
KERNEL = ("step", "any")
BASE = (0.0, 0.5)  # income from elsewhere: weaker selection
VARIANTS = list(itertools.product(MUTATION, KERNEL, BASE))
M = 11
LEVEL = np.round(np.linspace(0, 1, M), 1)  # efforts and demands; demand 0 = never leaves
GENERATIONS, LAST, CHECK = 100_000, 25_000, 1_000
FLOOR = 1e-9  # least reproduction, for types that lose more than they earn
MIN_GAP, KEPT, SLACK_GAP, MAX_SLACKERS = 0.25, 0.5, 0.25, 0.10
PASS_SHARE = 0.05
EPS = 1e-12


def pair_payoffs(k, h, c):
    """pay[i, j]: income per round of effort i with a partner of effort j. The food is split equally."""
    total = LEVEL[:, None] + LEVEL[None, :]
    return total**k / (total**k + h**k) / 2 - c * LEVEL[:, None]


def best_effort(pay) -> int:
    return int(np.argmax(np.diag(pay)))


def tempted(pay, e) -> list[int]:
    """Lower efforts that pose a dilemma to workers of effort e: the slacker earns more with the same partner, the
    partner earns less, and two such slackers earn less each."""
    return [u for u in range(e) if pay[u, e] > pay[e, e] + EPS and pay[e, u] < pay[e, e] - EPS
            and pay[u, u] < pay[e, e] - EPS]


@njit(cache=True)
def incomes(x, pay, solo, find, stay, choice, u):
    """Mean income per round of each type (effort i, demand a) at the steady state of pairs and singles for type
    frequencies x. u is the number of singles at the start of a round (first guess in, solution out).

    A single pairs with probability `find` with a random single. A pair that both accept lasts 1 / (1 - stay) rounds
    on average, any other pair one round."""
    m = x.shape[0]
    extra = 1 / (1 - stay) - 1  # rounds beyond the first in an accepted pair
    ok = np.empty((m, m))
    cum = np.empty((m, m))
    for it in range(10_000):
        total = u.sum()
        # cum[j, i]: singles of effort j that accept effort i
        for j in range(m):
            s = 0.0
            for b in range(m):
                s += u[j, b]
                cum[j, b] = s
            if not choice:
                cum[j, :] = s
        worst = 0.0
        for i in range(m):
            s = 0.0
            for a in range(m - 1, -1, -1):  # accepted partners: effort >= a who accept effort i
                s += cum[a, i]
                ok[i, a] = s
            if not choice:
                ok[i, :] = s
        for i in range(m):
            for a in range(m):
                new = x[i, a] / (1 - find + find * (1 + extra * ok[i, a] / total))
                worst = max(worst, abs(new - u[i, a]))
                u[i, a] = 0.5 * (u[i, a] + new)
        if worst < 1e-13:
            break
    total = u.sum()
    w = np.empty((m, m))
    for i in range(m):
        first = 0.0
        for j in range(m):
            first += cum[j, m - 1] * pay[i, j]
        s = 0.0
        for a in range(m - 1, -1, -1):
            s += cum[a, i] * pay[i, a]
            ok[i, a] = s
        for a in range(m):
            later = ok[i, a] if choice else s
            got = (1 - find) * solo + find * (first + extra * later) / total
            rounds = 1 - find + find * (1 + extra * _accepted(cum, i, a if choice else 0) / total)
            w[i, a] = got / rounds
    return w


@njit(cache=True)
def _accepted(cum, i, a):
    s = 0.0
    for j in range(a, cum.shape[0]):
        s += cum[j, i]
    return s


def kernel(kind) -> np.ndarray:
    """T[to, from] for one trait that mutates: to a neighbouring level, or to any level."""
    if kind == "any":
        return np.full((M, M), 1 / M)
    t = np.zeros((M, M))
    for q in range(M):
        for to in (q - 1, q + 1):
            t[min(max(to, 0), M - 1), q] += 0.5
    return t


@njit(cache=True)
def evolve(x, u, pay, solo, find, stay, choice, mu, t, base, generations):
    """Type frequencies x (and singles u) after some generations, with the lowest and highest mean effort and the
    highest share of slackers (at least three levels below the commonest effort) on the way."""
    m = x.shape[0]
    mix = (1 - mu) * np.eye(m) + mu * t
    low, high, slack = 1.0, 0.0, 0.0
    for _ in range(generations):
        w = incomes(x, pay, solo, find, stay, choice, u)
        x = x * np.maximum(base + w, FLOOR)
        x = x / x.sum()
        x = mix @ x @ mix.T
        eff = np.zeros(m)
        mean = 0.0
        for i in range(m):
            eff[i] = x[i].sum()
            mean += eff[i] * i / (m - 1)
        mode = np.argmax(eff)
        s = 0.0
        for i in range(m):
            if i <= mode - 3:
                s += eff[i]
        low, high, slack = min(low, mean), max(high, mean), max(slack, s)
    return x, low, high, slack


def start(effort, demand) -> np.ndarray:
    x = np.zeros((M, M))
    x[effort, demand] = 1.0
    return x


def slackers_lose(x, w, pay, e) -> bool:
    """Does every slacker that poses a dilemma, whatever its demand, earn less than the workers of effort e?"""
    worker = (x[e] * w[e]).sum() / x[e].sum()
    return bool(all((w[u] < worker - EPS).all() for u in tempted(pay, e)))


def simulate(eco, variant, choice, x, generations=GENERATIONS, last=LAST) -> dict:
    """Evolve, then judge the last generations: effort and slackers in every one, dilemma and the slackers' income
    every CHECK generations."""
    k, h, c, solo, life, find, split = eco
    mu, kind, base = variant
    pay, t, stay = pair_payoffs(k, h, c), kernel(kind), (1 - 1 / life) ** 2 * (1 - split)
    u = x.copy()
    x = evolve(x, u, pay, solo, find, stay, choice, mu, t, base, generations - last)[0]
    low, high, slack, demand, dil, lose, modes = 1.0, 0.0, 0.0, [], True, True, []
    for _ in range(last // CHECK):
        x, a, b, s = evolve(x, u, pay, solo, find, stay, choice, mu, t, base, CHECK)
        low, high, slack = min(low, a), max(high, b), max(slack, s)
        mode = int(x.sum(1).argmax())
        w = incomes(x, pay, solo, find, stay, choice, u.copy())
        dil, lose = dil and bool(tempted(pay, mode)), lose and slackers_lose(x, w, pay, mode)
        demand.append(float(x.sum(0) @ LEVEL))
        modes.append(mode)
    return {"low": low, "high": high, "slackers": slack, "demand": float(np.mean(demand)), "mode": modes[-1],
            "modes": len(set(modes)), "dilemma": dil, "slackers_lose": lose, "x": x}


CONDITIONS = ("lost_without_choice", "effort_kept", "few_slackers", "slackers_lose", "dilemma")


def kept(best, on, off) -> dict:
    """Is cooperation kept with choice and lost without it, with a dilemma that slackers lose?"""
    gap = best - off["high"]
    out = {"gap": float(gap), "lost_without_choice": bool(gap >= MIN_GAP),
           "effort_kept": bool(on["low"] >= off["high"] + KEPT * gap),
           "few_slackers": bool(on["slackers"] <= MAX_SLACKERS),
           "slackers_lose": on["slackers_lose"], "dilemma": on["dilemma"]}
    out["good"] = all(out[q] for q in CONDITIONS)
    return out


ECOLOGIES = list(itertools.product(STEEP, NEED, COST, SOLO, LIFE, FIND, SPLIT))


def ecology(eco) -> dict:
    """All variants. Cooperative start: everybody works the best effort and demands it. The start for spread from rare
    is the commonest effort that evolved without choice, in everybody, and nobody leaves: more work and any
    demand come in by mutation only."""
    pay = pair_payoffs(*eco[:3])
    best = best_effort(pay)
    out = {"eco": list(eco), "best": float(LEVEL[best]), "dilemma_at_best": bool(tempted(pay, best)), "variants": {}}
    if not out["dilemma_at_best"]:
        return out
    for v in VARIANTS:
        on = simulate(eco, v, True, start(best, best))
        off = simulate(eco, v, False, start(best, best))
        rare = simulate(eco, v, True, start(off["mode"], 0))
        res = kept(LEVEL[best], on, off)
        # starting rare: nobody at the start works as much as is kept in the end
        res["spreads"] = bool(kept(LEVEL[best], rare, off)["good"] and rare["mode"] >= off["mode"] + 3)
        res["runs"] = {name: {q: float(r[q]) for q in ("low", "high", "slackers", "demand", "mode", "modes")}
                       for name, r in (("on", on), ("off", off), ("rare", rare))}
        out["variants"]["_".join(map(str, v))] = res
    return out


def judge(rows) -> dict:
    table = {tuple(r["eco"]): r["variants"] for r in rows}

    def every(eco, key):
        v = table.get(eco, {})
        return len(v) == len(VARIANTS) and all(q[key] for q in v.values())

    def robust(key):
        out = []
        for eco in table:
            i = COST.index(eco[2])
            if 0 < i < len(COST) - 1 and all(every((*eco[:2], COST[q], *eco[3:]), key) for q in (i - 1, i, i + 1)):
                out.append(eco)
        return out

    level2, level1 = robust("good"), robust("spreads")
    both = [q for q in level2 if q in set(level1)]
    names = ["_".join(map(str, v)) for v in VARIANTS]
    posed = [q for q in table if table[q]]
    return {"ecologies": len(table), "with_dilemma": len(posed), "robust": len(level2),
            "robust_share": len(level2) / len(table), "passed": len(level2) / len(table) >= PASS_SHARE,
            "robust_spreads": len(level1), "robust_spreads_too": len(both),
            "good_by_variant": {n: sum(table[q][n]["good"] for q in posed) for n in names},
            "spreads_by_variant": {n: sum(table[q][n]["spreads"] for q in posed) for n in names},
            "good_in_all_variants": sum(every(q, "good") for q in posed),
            "misses_by_variant": {n: {key: sum(not table[q][n][key] for q in posed) for key in
                                      CONDITIONS} for n in names},
            "settings": [list(q) for q in level2], "spreading_settings": [list(q) for q in both]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    rows = []
    with Pool(a.workers) as pool:
        for i, r in enumerate(pool.imap(ecology, ECOLOGIES, chunksize=4), 1):
            rows.append(r)
            if i % 100 == 0:
                print(i, "/", len(ECOLOGIES), flush=True)
    v = judge(rows)
    (a.out / "rows.json").write_text(json.dumps(rows))
    (a.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print(json.dumps({k: x for k, x in v.items() if "settings" not in k}, indent=1))


if __name__ == "__main__":
    main()
