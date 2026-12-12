"""Joint harvest without prey: an exact payoff screen (registered in PREREG.md). No simulation, no random numbers.

A group of n gatherers stands at a food patch that takes joint work. Gatherer i works with effort e_i in [0, 1] at cost
c * e_i; the harvest is V * B(E), E the summed effort, V = 1. The food is split equally, except a part `tie` that goes
by effort. A rare invader (a slacker or over-worker of any effort, or a loner who forages alone for `solo`) meets its
own type among its group-mates with probability r each, and competes for the next generation with its own group (share
`local`) and the whole population (1 - local).

    .conda/bin/python -m ecological_models.joint_harvest_screen.screen --out <dir>
"""
from __future__ import annotations

import argparse
import itertools
import json
from math import comb
from pathlib import Path

import numpy as np

# ---- registered settings (PREREG.md) ----
STEEP = (2, 4, 8)  # k: how sharply the harvest needs joint work
NEED = (1.5, 3.0)  # h: summed effort that brings half the harvest
COST = (0.02, 0.05, 0.1, 0.2, 0.3)  # full effort, as a share of the patch's food
SIZE = (2, 3, 4, 6, 8)
TIE = (0.0, 0.25, 0.5)  # part of the food that goes by effort
SOLO = (0.0, 0.05, 0.1)  # foraging alone, as a share of the patch's food
R = (0.0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.5)
LOCAL = (0.0, 0.25, 0.5, 0.75)
EFFORT = np.round(np.linspace(0, 1, 21), 2)
LONER = len(EFFORT)  # index of the loner among the invaders
MIN_EFFORT = 0.25
GAP, MARGIN = 0.25, 0.01  # slackers this far below must lose at least this share of the residents' net payoff
JUDGED_R, JUDGED_LOCAL, NEIGHBOUR_R = 0.2, 0.5, (0.15, 0.25)
PASS_SHARE = 0.05
EPS = 1e-12


def harvest(total, k, h):
    """B(E) = E^k / (E^k + h^k); k = 0 is the linear reference E / h used in the tests."""
    total = np.asarray(total, float)
    return total / h if k == 0 else total**k / (total**k + h**k)


def payoffs(k, h, c, n, tie, solo):
    """own[j, u, e], group[j, u, e]: payoff of an invader u, and the mean payoff in its group, when j of its n - 1
    group-mates are invaders too and the others are residents e. The last u is the loner."""
    m = len(EFFORT)
    u, e = EFFORT[:, None], EFFORT[None, :]
    own, group = np.empty((n, m + 1, m)), np.empty((n, m + 1, m))
    for j in range(n):
        inv, res = j + 1, n - j - 1
        total = inv * u + res * e
        food = harvest(total, k, h)
        with np.errstate(divide="ignore", invalid="ignore"):
            part = np.where(total > 0, u / np.where(total > 0, total, 1), 1 / n)
        own[j, :m] = food * ((1 - tie) / n + tie * part) - c * u
        group[j, :m] = (food - c * total) / n
        # loners leave; the residents share what they harvest
        own[j, m] = solo
        group[j, m] = (inv * solo + (harvest(res * EFFORT, k, h) - c * res * EFFORT if res else 0.0)) / n
    return own, group


def advantage(own, group, r, local):
    """Growth advantage of each rare invader u over residents e."""
    n = own.shape[0]
    w = np.array([comb(n - 1, j) * r**j * (1 - r) ** (n - 1 - j) for j in range(n)])
    resident = own[0, np.arange(len(EFFORT)), np.arange(len(EFFORT))]  # everybody e
    return np.tensordot(w, own - local * group, 1) - (1 - local) * resident


def rare_worker(own, group, eco, e, r, local) -> dict:
    """A rare worker at effort index e among idlers and among loners: does it invade, and does working cost it payoff
    with its group-mates (kin included, probability r each) held as they are?"""
    k, h, c, n, tie, solo = eco
    w = np.array([comb(n - 1, j) * r**j * (1 - r) ** (n - 1 - j) for j in range(n)])
    inv = np.arange(1, n + 1)
    # idling with the same j working mates: n - j idlers among j workers
    idle = own[n - inv, 0, e]
    # among loners only the workers are present and share the food
    pay = harvest(inv * EFFORT[e], k, h) / inv - c * EFFORT[e]
    mean = (inv * pay + (n - inv) * solo) / n
    return {"invades_idlers": bool(advantage(own, group, r, local)[e, 0] > EPS),
            "invades_loners": bool(w @ (pay - local * mean) - (1 - local) * solo > EPS),
            "costly_among_idlers": bool(w @ (own[:, e, 0] - idle) < -EPS),
            "costly_among_loners": bool(w @ pay - solo < -EPS)}


def assess(own, group, r, local, eco) -> dict | None:
    """The highest effort that resists every invader, and what it costs. None if no effort of MIN_EFFORT or more does."""
    m = len(EFFORT)
    idx = np.arange(m)
    adv = advantage(own, group, r, local)
    resident = own[0, idx, idx]
    n = own.shape[0]
    for e in range(m - 1, -1, -1):
        if EFFORT[e] < MIN_EFFORT:
            return None
        others = np.delete(np.arange(m + 1), e)
        if resident[e] <= 0 or (adv[others, e] >= -EPS).any():
            continue
        far = [u for u in range(m) if EFFORT[u] <= EFFORT[e] - GAP + 1e-9] + [LONER]
        strong = bool((adv[far, e] <= -MARGIN * resident[e]).all())
        # cheaters tempted: with the same group-mates they earn more, the mates earn less, and all-cheaters earn less
        tempted = []
        for u in [*range(e), LONER]:
            gain = own[0, u, e] - resident[e]
            mates = (n * group[0, u, e] - own[0, u, e]) / (n - 1)
            alone = own[n - 1, u, e]  # everybody u
            if gain > EPS and mates < resident[e] - EPS and alone < resident[e] - EPS:
                tempted.append((float(gain), u))
        out = {"effort": float(EFFORT[e]), "net": float(resident[e]), "strong": strong, "dilemma": bool(tempted),
               "weakest_loss": float(-adv[far, e].max() / resident[e])}
        if tempted:
            gain, u = max(tempted)
            out["best_cheat"] = "loner" if u == LONER else float(EFFORT[u])
            out["best_cheat_gain"] = gain / float(resident[e])
            off = advantage(own, group, 0.0, local)
            out["cheats_win_without_kin"] = bool(all(off[u, e] > EPS for _, u in tempted))
        out.update(rare_worker(own, group, eco, e, r, local))
        return out
    return None


def selfish(own, group) -> float:
    """Highest effort that resists every invader without kin or local competition (0 if none)."""
    adv = advantage(own, group, 0.0, 0.0)
    for e in range(len(EFFORT) - 1, -1, -1):
        if (adv[np.delete(np.arange(LONER + 1), e), e] < -EPS).all():
            return float(EFFORT[e])
    return 0.0


def good(a: dict | None) -> bool:
    """Level 2 with a dilemma: some effort resists every invader by a margin, cheating tempts, and without kin the
    tempted cheaters win."""
    return bool(a and a["strong"] and a["dilemma"] and a["cheats_win_without_kin"])


ECOLOGIES = list(itertools.product(STEEP, NEED, COST, SIZE, TIE, SOLO))


def run() -> list[dict]:
    rows = []
    for eco in ECOLOGIES:
        own, group = payoffs(*eco)
        rows.append({"eco": list(eco), "selfish_effort": selfish(own, group),
                     "cells": {f"{r}_{a}": assess(own, group, r, a, eco) for r in R for a in LOCAL}})
    return rows


def judge(rows: list[dict]) -> dict:
    table = {tuple(x["eco"]): x["cells"] for x in rows}

    def at(eco, r, a=JUDGED_LOCAL):
        return table.get(eco, {}).get(f"{r}_{a}")

    robust = []
    for eco in table:
        k, h, c, n, tie, solo = eco
        i = COST.index(c)
        # both neighbours in cost are needed, so the lowest and highest cost can never be robust
        near = [(k, h, COST[q], n, tie, solo) for q in (i - 1, i + 1) if 0 <= q < len(COST)]
        if len(near) == 2 and good(at(eco, JUDGED_R)) and all(good(at(eco, r)) for r in NEIGHBOUR_R) \
                and all(good(at(q, JUDGED_R)) for q in near):
            robust.append(eco)
    grid = {f"{r}_{a}": sum(good(at(q, r, a)) for q in table) for r in R for a in LOCAL}
    rare = [q for q in robust if at(q, JUDGED_R)["invades_idlers"] and at(q, JUDGED_R)["invades_loners"]]
    costly = [q for q in rare if at(q, JUDGED_R)["costly_among_idlers"]]
    share = len(robust) / len(table)
    return {"ecologies": len(table), "robust": len(robust), "robust_share": share, "passed": share >= PASS_SHARE,
            "robust_rare_invades": len(rare), "robust_rare_invades_at_cost": len(costly),
            "robust_rare_invades_costly_among_loners_too": sum(at(q, JUDGED_R)["costly_among_loners"] for q in costly),
            "settings": [list(q) for q in robust], "costly_rare_settings": [list(q) for q in costly],
            "good_by_r_and_local": grid,
            "kept_any_by_r_and_local": {f"{r}_{a}": sum(at(q, r, a) is not None for q in table) for r in R for a in LOCAL},
            "good_at_judged": grid[f"{JUDGED_R}_{JUDGED_LOCAL}"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=False)
    rows = run()
    v = judge(rows)
    (a.out / "rows.json").write_text(json.dumps(rows))
    (a.out / "verdict.json").write_text(json.dumps(v, indent=1))
    print(json.dumps({k: x for k, x in v.items() if "settings" not in k}, indent=1))


if __name__ == "__main__":
    main()
