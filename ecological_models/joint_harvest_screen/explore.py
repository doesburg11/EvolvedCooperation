"""After the verdict, not registered: why the screen failed. Reads data/screen/rows.json."""
import json
from collections import Counter
from pathlib import Path

import numpy as np

from ecological_models.joint_harvest_screen import screen as s

rows = json.loads((Path(__file__).parent / "data/screen/rows.json").read_text())
cell = f"{s.JUDGED_R}_{s.JUDGED_LOCAL}"
kinds, where = Counter(), []
for x in rows:
    a = x["cells"][cell]
    kinds["no effort kept" if a is None else "kept, no dilemma" if not a["dilemma"] else
          "kept, dilemma, margin under 1%" if not a["strong"] else "GOOD"] += 1
    if s.good(a):
        where.append((x["eco"], a["effort"], round(a["weakest_loss"], 3), a["best_cheat"], round(a["best_cheat_gain"], 3)))
print("judged point:", dict(kinds))
for q in where:
    print(q)
for i, name in enumerate(("k", "h", "c", "n", "tie", "solo")):
    print(name, dict(sorted(Counter(q[0][i] for q in where).items())))
kept = [(x["eco"], x["cells"][cell]) for x in rows if x["cells"][cell]]
print("kept at the judged point by n:", dict(sorted(Counter(e[3] for e, _ in kept).items())))

# robust by the registered rule at other values of local competition
for local in s.LOCAL:
    s.JUDGED_LOCAL = local
    v = s.judge(rows)
    print("robust if local =", local, ":", v["robust"], "invaded by rare workers", v["robust_rare_invades"],
          "at a cost", v["robust_rare_invades_at_cost"])


def any_good(own, group, r, local):
    """Is any effort GOOD, not only the highest one kept?"""
    m = len(s.EFFORT)
    adv, off = s.advantage(own, group, r, local), s.advantage(own, group, 0.0, local)
    n = own.shape[0]
    for e in range(m):
        net = own[0, e, e]
        if s.EFFORT[e] < s.MIN_EFFORT or net <= 0 or (np.delete(adv[:, e], e) >= -s.EPS).any():
            continue
        far = [u for u in range(m) if s.EFFORT[u] <= s.EFFORT[e] - s.GAP + 1e-9] + [s.LONER]
        if (adv[far, e] > -s.MARGIN * net).any():
            continue
        t = [u for u in [*range(e), s.LONER] if own[0, u, e] > net + s.EPS and own[n - 1, u, e] < net - s.EPS
             and (n * group[0, u, e] - own[0, u, e]) / (n - 1) < net - s.EPS]
        if t and (off[t, e] > s.EPS).all():
            return True
    return False


table = {}
for eco in s.ECOLOGIES:
    own, group = s.payoffs(*eco)
    table[eco] = {r: any_good(own, group, r, 0.5) for r in (0.15, 0.2, 0.25)}
rob = 0
for eco in s.ECOLOGIES:
    i = s.COST.index(eco[2])
    if 0 < i < len(s.COST) - 1 and all(table[eco].values()):
        rob += all(table[(*eco[:2], s.COST[q], *eco[3:])][0.2] for q in (i - 1, i + 1))
print("any kept effort GOOD at the judged point:", sum(v[0.2] for v in table.values()), "robust:", rob)
