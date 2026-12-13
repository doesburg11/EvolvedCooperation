"""Scoping after the verdict (not registered): would work that depends on the partner's last act hold off slackers?

Same pairs, harvest and grid as screen.py (k, h, c, solo). Everybody works the best pair effort e* first; after a round in which
the partner worked at least e* a resident works again, after less it works with chance `forgive` (0 or 1/3; the
better one counts). The control works always. Intended work fails (effort 0) with chance `error`. Partnerships last `rounds` rounds on
average. Rare invaders: any effort level with any of the 8 deterministic rules (work or not: first round, after work,
after slack), so also every fixed effort. Exact expected incomes.

    .conda/bin/python -m ecological_models.joint_harvest_partner_choice.scope_conditional
"""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

from ecological_models.joint_harvest_partner_choice import screen as s

ROUNDS = (1.25, 1.5, 2, 3, 5, 10, 30, 100)
ERRORS = (0.0, 0.05, 0.1)
FORGIVE = (0.0, 1 / 3)
MARGIN, SLACK = 0.99, 0.9  # a slacker works at most 0.9 of what a resident does, and must earn at most 0.99 of its income
RULES = list(itertools.product((0.0, 1.0), repeat=3))


def meet(pay, i, rule_i, j, rule_j, stay, error):
    """Mean income and effort per round of a player with effort level i and (first, after work, after slack) chances
    `rule_i`, in a partnership with (j, rule_j). Work means an effort of at least that of the resident, level j."""
    acts = [(a, b) for a in (0, 1) for b in (0, 1)]  # did each carry out its work?

    def chances(p, q):
        p, q = p * (1 - error), q * (1 - error)
        return [(p if a else 1 - p) * (q if b else 1 - q) for a, b in acts]

    seen = i >= j  # the other sees the player's work as work
    step = np.array([chances(rule_i[1] if b else rule_i[2], rule_j[1] if a and seen else rule_j[2]) for a, b in acts])
    visits = (1 - stay) * np.linalg.solve(np.eye(4) - stay * step.T, chances(rule_i[0], rule_j[0]))
    return (float(visits @ [pay[i * a, j * b] for a, b in acts]), float(visits @ [s.LEVEL[i * a] for a, b in acts]))


def hold(pay, e, solo, stay, error, forgive) -> dict:
    """Do residents keep out every slacker? Also the best income among invaders that work about as much."""
    me = (1.0, 1.0, forgive)
    income, effort = meet(pay, e, me, e, me, stay, error)
    slack, near = 0.0, 0.0
    first = True
    for i in range(s.M):
        for rule in RULES:
            got, work = meet(pay, i, rule, e, me, stay, error)
            if work <= SLACK * effort:
                slack, first = (got if first else max(slack, got)), False
            else:
                near = max(near, got)
    ok = income > solo and income > 0 and slack <= MARGIN * income
    return {"ok": bool(ok), "income": income, "slacker": slack, "near_worker": near}


def main() -> None:
    settings = list(itertools.product(s.STEEP, s.NEED, s.SOLO, range(len(s.COST))))
    base = {}
    for k, h, solo, c in settings:
        pay = s.pair_payoffs(k, h, s.COST[c])
        e = s.best_effort(pay)
        t = s.tempted(pay, e) if pay[e, e] > solo else []
        base[k, h, solo, c] = (pay, e, solo, bool(t), 0 in t)
    rows = []
    for error, rounds, memory in itertools.product(ERRORS, ROUNDS, (True, False)):
        ok, near = {}, 0.0
        for q, (pay, e, solo, dilemma, _) in base.items():
            if dilemma:
                r = [hold(pay, e, solo, 1 - 1 / rounds, error, f) for f in (FORGIVE if memory else (1.0,))]
                ok[q] = any(x["ok"] for x in r)
                near = max([near, *(x["near_worker"] / x["income"] for x in r if x["ok"])])
        wide = [q for q in ok if 0 < q[3] < len(s.COST) - 1 and all(ok.get((*q[:3], q[3] + d), False) for d in (-1, 0, 1))]
        rows.append({"error": error, "rounds": rounds, "conditional": memory, "dilemma": len(ok), "hold": sum(ok.values()),
                     "hold_also_at_neighbouring_costs": len(wide), "idling_tempts": sum(base[q][4] for q in ok),
                     "hold_where_idling_tempts": sum(v and base[q][4] for q, v in ok.items()), "best_near_worker": near})
        print(rows[-1])
    out = Path(__file__).parent / "data" / "scope_conditional.json"
    out.write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
