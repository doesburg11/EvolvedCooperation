"""Descriptive numbers after the verdict (RESULTS.md section 1); changes nothing in the verdict.

    .conda/bin/python -m ecological_models.joint_harvest_reciprocity.explore
"""
import collections
import gzip
import json
from pathlib import Path

import numpy as np

from ecological_models.joint_harvest_reciprocity import screen as s

HERE = Path(__file__).parent / "data" / "screen"


def main() -> None:
    with gzip.open(HERE / "results.jsonl.gz", "rt") as f:
        runs = [json.loads(line) for line in f]
    v, rows = s.judge(runs)
    saved = json.loads((HERE / "verdict.json").read_text())
    print("verdict recomputed, equal to the saved one:", json.loads(json.dumps(v)) == saved)

    def mean(x, arm, q="effort"):
        return float(np.mean([r[arm][q] for r in x]))

    for arm in ("memory", "shuffled", "rare"):
        met = {q: sum(r[arm][q] >= s.STEADY for r in runs) for q in ("steady", "lose", "tempts")}
        print(arm, "runs meeting each condition", met, "highest", {q: round(max(r[arm][q] for r in runs), 3) for q in (*met, "effort")})
    for rounds in s.ROUNDS:
        for error in s.ERROR:
            x = [r for r in runs if r["eco"][3:] == [rounds, error]]
            print(rounds, error, *(round(mean(x, a), 3) for a in ("memory", "shuffled", "rare")),
                  "forgiveness, demand", round(mean(x, "memory", "forgive"), 2), round(mean(x, "memory", "demand"), 2))
    eco = collections.defaultdict(list)
    for r in runs:
        eco[tuple(r["eco"])].append(r)
    gap = [mean(x, "memory") - mean(x, "shuffled") for x in eco.values()]
    print("ecologies: memory above shuffled by more than 0, 0.1, 0.25:", *(sum(g > q for g in gap) for q in (0, 0.1, 0.25)))
    print("ecologies lost in all variants", sum(all(n["lost"] >= s.NEED_SEEDS for n in r["variants"]) for r in rows))
    print("tenths", np.mean([r["memory"]["tenths"] for r in runs], 0).round(3))
    high = [r for r in runs if r["memory"]["effort"] >= 0.5]
    only = [r for r in high if r["shuffled"]["effort"] <= s.LOST]
    for name, x in (("memory effort at least 0.5 e*", high), ("and lost when shuffled", only)):
        print(name, len(x), {q: round(mean(x, "memory", q), 3) for q in ("effort", "steady", "lose", "tempts", "forgive", "demand")},
              "ecologies", len({tuple(r["eco"]) for r in x}))
    ratio = []  # what the partner gains when you work instead of idling, divided by what that costs you, at e*
    for k, h, c in s.settings():
        pay = s.pair_payoffs(k, h, s.COST[c])
        e = s.best_effort(pay)
        ratio.append((pay[e, e] - pay[e, 0]) / (pay[0, e] - pay[e, e]))
    print("benefit to the partner / own cost: lowest, median, highest", np.quantile(ratio, [0, 0.5, 1]).round(2), "at least 3 in",
          sum(x >= 3 for x in ratio), "of", len(ratio))


if __name__ == "__main__":
    main()
