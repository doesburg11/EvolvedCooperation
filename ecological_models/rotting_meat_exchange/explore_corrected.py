"""The corrected screen and the test of entry check 6, described after the verdict (RESULTS.md, section 2). Judges nothing.

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.explore_corrected

Output kept in data/corrected_explore.txt. What evolved per ecology: `explore.py --data <folder>/data/screen_corrected`.
The last lines need data/screen_corrected/runs.jsonl (not in git; the seeds reproduce it) and are left out without it.
"""
import gzip
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import steps as st
from ecological_models.rotting_meat_exchange import world as w

DATA = Path(__file__).with_name("data")
BEST = [e for e in w.ECOLOGIES if e[1] == 1 and e[0] >= 20]
GROUPS = {"8 best": BEST, "other 16": [e for e in w.ECOLOGIES if e not in BEST]}


def main():
    runs = defaultdict(list)
    with gzip.open(DATA / "screen_corrected" / "runs.jsonl.gz", "rt") as f:
        for r in map(json.loads, f):
            runs[tuple(r["eco"]), r["arm"]].append(r)
    taken = {k: np.mean([s.judged(r["taken"]).mean() for r in v]) for k, v in runs.items()}

    print("1. Giving at the end of the path (set 1, set 2) and in the screen (from givers, from rare), start type = 1")
    paths = {(p["set"], tuple(p["eco"]), p["path"]): p for p in json.loads((DATA / "rule" / "paths.json").read_text())}
    for e in w.ECOLOGIES:
        a, b = (paths[k, e, "from givers"] for k in (1, 2))
        print("  ", e, "ends", a["end"], b["end"], "giving %.2f %.2f | %.2f %.2f" % (a["giving"], b["giving"], *(taken[e, x] / taken[e, "all give"] for x in ("memory", "rare"))))

    print("\n2. Steps from the types where the judged paths from givers ended in set 1: advantage against 1 / (number of foragers)")
    births = defaultdict(list)
    with open(DATA / "rule" / "evaluations.jsonl") as f:
        for r in map(json.loads, f):
            if r["seed"] < st.SEEDS:                         # set 1
                births[tuple(r["eco"]), tuple(r["type"])].append(r)
    for name, group in GROUPS.items():
        near = n = 0
        for e in group:
            for t in paths[1, e, "from givers"]["end"]:
                v = births[e, tuple(t)]
                gain = np.mean([r["births"][1:] for r in v], 0) - 1
                near += int((abs(gain) <= 1 / np.mean([r["N"] for r in v])).sum())
                n += len(gain)
        print(f"   {name}: {near} of {n} steps within the threshold either way")

    print("\n3. The first eight stretches of 10,000 days, and the judged half")
    for name, group in GROUPS.items():
        print(f"   {name}; giving of the start type {np.mean([taken[e, 'all give'] for e in group]):.2f}")
        for arm in ("memory, mutation 0.005", "memory", "memory, mutation 0.05"):
            for k in ("taken", "keep", "limit", "never"):
                print("     ", arm, k, np.round(np.mean([r[k][:8] + [s.judged(r[k]).mean()] for e in group for r in runs[e, arm]], 0), 2))
    more = [taken[e, "memory, mutation 0.05"] > taken[e, "memory, mutation 0.005"] for e in w.ECOLOGIES]
    print(f"   giving higher with 5% mutation than with 0.5% in {sum(more)} of 24 ecologies")

    print("\n   Judged half, range over ecologies; stingy givers: share of those with a limit above 0 that keep at least six tenths")
    for name, group in GROUPS.items():
        m = {k: [np.mean([s.judged(r[k]).mean() for r in runs[e, "memory"]]) for e in group] for k in ("limit", "forget", "always", "kin", "cheaters", "never")}
        m["stingy givers"] = [(c - n) / (1 - n) for c, n in zip(m.pop("cheaters"), m.pop("never"))]
        print(f"   {name}:", ", ".join("%s %.3f-%.3f" % (k, min(v), max(v)) for k, v in m.items()))
    kin = [np.mean([s.judged(r["kin"]).mean() for r in v]) for v in runs.values()]
    print("   close kin among new pairs, all arms: %.4f-%.4f" % (min(kin), max(kin)))

    print("\n4. Single newcomers in the populations that evolved, neutral newcomer = 1 (range over ecologies)")
    trials = defaultdict(list)
    for x in json.loads((DATA / "newcomers" / "newcomers.json").read_text()):
        trials[tuple(x["eco"]), x["name"]].append(x)
    for kind in ("never", "half-hearted", "never, shuffled", "half-hearted, shuffled"):
        other = "neutral" + kind[len(kind.split(",")[0]):]
        for name, group in GROUPS.items():
            out = []
            for m in ("rare", "won"):
                pair = [[np.array([x[m] for x in trials[e, k]]) for k in (kind, other)] for e in group]
                ratio = [a.mean() / b.mean() for a, b in pair]
                out.append("%s %.2f-%.2f (more in %d, less in %d)" % (
                    {"rare": "while rare", "won": "takeovers"}[m], min(ratio), max(ratio), sum(s.more_often(a, b) for a, b in pair), sum(s.more_often(b, a) for a, b in pair)))
            print(f"   {kind}; {name}:", "; ".join(out))
    print("   both cheaters gain without memory in:", [tuple(c["eco"]) for c in json.loads((DATA / "newcomers" / "summary.json").read_text())["criteria"] if c["cheating pays without memory"]])

    full = DATA / "screen_corrected" / "runs.jsonl"
    if full.exists():
        print("\n5. Final populations: number of types, share of the commonest: mean of the group, and range of the means per ecology")
        mix = defaultdict(list)
        with open(full) as f:
            for r in map(json.loads, f):
                if r["arm"] in ("memory", "memory, mutation 0.005"):
                    c = Counter((x[w.K], x[w.L], x[w.F]) for x in r["final"])
                    mix[r["arm"], tuple(r["eco"])].append((len(c), max(c.values()) / len(r["final"])))
        for arm in ("memory", "memory, mutation 0.005"):
            for name, group in GROUPS.items():
                v = np.array([np.mean(mix[arm, e], 0) for e in group])
                print("  ", arm, name, "%.1f %.2f" % tuple(v.mean(0)), "| %.1f-%.1f %.2f-%.2f" % (v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()))


if __name__ == "__main__":
    main()
