"""After the verdict, not registered: why the screen failed. Reads data/screen/rows.json."""
import json
from collections import Counter
from pathlib import Path

import numpy as np

from ecological_models.joint_harvest_partner_choice import screen as s

rows = json.loads((Path(__file__).parent / "data/screen/rows.json").read_text())
table = {tuple(r["eco"]): r["variants"] for r in rows if r["variants"]}
best = {tuple(r["eco"]): r["best"] for r in rows}
names = ["_".join(map(str, v)) for v in s.VARIANTS]
NAMES = ("k", "h", "c", "solo", "life", "find", "split")

print("variant: lost without choice | of those: effort kept, GOOD, mean demand in the judged period when kept / not kept | misses if kept")
for n in names:
    lost = [q for q in table if table[q][n]["lost_without_choice"]]
    keep = [q for q in lost if table[q][n]["effort_kept"]]
    rest = [q for q in lost if not table[q][n]["effort_kept"]]
    dem = [np.mean([table[q][n]["runs"]["on"]["demand"] / best[q] for q in g]) if g else np.nan for g in (keep, rest)]
    miss = {c: sum(not table[q][n][c] for q in keep) for c in ("few_slackers", "slackers_lose", "dilemma")}
    print(n, len(lost), len(keep), sum(table[q][n]["good"] for q in lost), np.round(dem, 2), miss)

lost = [q for q in table if all(table[q][n]["lost_without_choice"] for n in names)]
print("lost without choice in every variant:", len(lost))
every = [q for q in table if all(table[q][n]["good"] for n in names)]
print("GOOD in every variant:", len(every))
for q in every:
    print(dict(zip(NAMES, q)), {n: round(table[q][n]["runs"]["on"]["low"], 2) for n in names[:1]},
          "neighbours GOOD in (of 8):", [sum(table[p][n]["good"] for n in names) if p in table else None
                                          for i in [s.COST.index(q[2])] for c in s.COST[max(i - 1, 0):i + 2]
                                          for p in [(*q[:2], c, *q[3:])] if c != q[2]],
          "spreads in", sum(table[q][n]["spreads"] for n in names))
anyg = Counter()
for q in table:
    anyg[sum(table[q][n]["good"] for n in names)] += 1
print("ecologies by number of variants in which they are GOOD:", dict(sorted(anyg.items())))
for i, name in enumerate(NAMES):
    print(name, {v: (sum(table[q][n]["good"] for q in table if q[i] == v for n in names),
                     sum(table[q][n]["lost_without_choice"] for q in table if q[i] == v for n in names))
                 for v in sorted({q[i] for q in table})}, "(GOOD, lost without choice; all variants)")


def robust(variants, key="good"):
    ok = {q for q in table if all(table[q][n][key] for n in variants)}
    return [q for q in ok if 0 < s.COST.index(q[2]) < len(s.COST) - 1
            and all((*q[:2], s.COST[s.COST.index(q[2]) + d], *q[3:]) in ok for d in (-1, 1))]


for n in names:
    print("robust in cost if only this variant counted:", n, len(robust([n])), "spread", len(robust([n], "spreads")))
for label, group in (("small steps", "step"), ("any level", "any")):
    print("robust if only", label, len(robust([n for n in names if group in n])))
print("commonest effort changed in the judged period (with choice):",
      {n: sum(table[q][n]["runs"]["on"]["modes"] > 1 for q in table) for n in names})
