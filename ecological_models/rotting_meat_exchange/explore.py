"""What evolved in the registered screen. Made after the verdict; describes, does not judge (RESULTS.md).

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.explore [--data <folder of the screen>]

Reads data/screen/runs.jsonl.gz: the registered runs without their final populations (those only fed the newcomer trials, which were
never reached). `--pack` makes that file from runs.jsonl, which is not in git (60 MB; the seeds reproduce it exactly).
"""
import gzip
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import world as w

DATA = Path(__file__).with_name("data") / "screen"


def load():
    runs = defaultdict(list)
    with gzip.open(DATA / "runs.jsonl.gz", "rt") as f:
        for r in map(json.loads, f):
            runs[tuple(r["eco"]), r["arm"]].append(r)
    return runs


def describe(runs, eco, arm):
    """Means over runs of the judged half. Giving is relative to the start type, foragers to never-givers."""
    v = runs[eco, arm]
    m = lambda x, k: np.mean([s.judged(r[k]).mean() for r in x])
    full = m(runs[eco, "all give"], "taken")
    bar = [s.judged(r["taken"]) >= s.LASTS * full for r in v]
    return dict(giving=m(v, "taken") / full, foragers=m(v, "N") / m(runs[eco, "none give"], "N") - 1, held=sum(b.sum() >= s.STRETCHES and b[-1] for b in bar),
                stretches=np.mean(bar), lost=sum(s.lost(r, full) for r in v), few_cheaters=sum(s.judged(r["cheaters"]).mean() <= s.CHEATERS for r in v),
                **{k: m(v, k) for k in ("cheaters", "never", "always", "keep", "limit", "forget", "kin")})


if __name__ == "__main__":
    if "--data" in sys.argv:
        DATA = Path(sys.argv[sys.argv.index("--data") + 1])
    if "--pack" in sys.argv:
        with open(DATA / "runs.jsonl") as f, gzip.GzipFile(DATA / "runs.jsonl.gz", "wb", mtime=0) as g:
            for r in map(json.loads, f):
                r.pop("final")
                g.write((json.dumps(r, separators=(",", ":")) + "\n").encode())
    runs = load()
    assert all(r["full"] for v in runs.values() for r in v)
    all_ = {a: {e: describe(runs, e, a) for e in w.ECOLOGIES} for a in s.ARMS}
    for arm in s.ARMS:
        print(f"\n{arm} ({s.ARMS[arm][3]} runs): giving, foragers | runs that held the giving bar, lost it, had few cheaters | cheaters never always keep limit forget")
        for e, d in all_[arm].items():
            print("  ", e, "%.2f %+.0f%% | %d %d %d | %.2f %.2f %.2f %.1f %.1f %.2f" % (
                d["giving"], 100 * d["foragers"], d["held"], d["lost"], d["few_cheaters"], *(d[k] for k in ("cheaters", "never", "always", "keep", "limit", "forget"))))
    more = [all_["memory"][e]["giving"] - all_["shuffled"][e]["giving"] for e in w.ECOLOGIES]
    print(f"\nmemory against shuffled: giving higher in {sum(x > 0 for x in more)} of 24 ecologies, by {min(more):.2f} to {max(more):.2f}")
    gap = [abs(all_["memory"][e]["giving"] - all_["rare"][e]["giving"]) for e in w.ECOLOGIES]
    print(f"started with givers or with never-givers: giving differs by at most {max(gap):.2f}")
    good = [e for e in w.ECOLOGIES if e[1] == 1 and e[0] >= 20]
    for name, group in (("half-life 1, carcass 20 or 40", good), ("the other 16", [e for e in w.ECOLOGIES if e not in good]), ("all 24", w.ECOLOGIES)):
        print(name, "| memory |", ", ".join("%s %.2f-%.2f" % (k, min(all_["memory"][e][k] for e in group), max(all_["memory"][e][k] for e in group))
                                           for k in ("giving", "foragers", "cheaters", "never", "keep", "limit", "forget")))
    early = np.mean([[r["taken"][:10] for r in runs[e, "memory"]] for e in good], (0, 1))
    stingy = np.mean([[r["keep"][:10] for r in runs[e, "memory"]] for e in good], (0, 1))
    print("those 8, memory, first ten stretches of 10,000 days: giving", np.round(early, 2), "keep", np.round(stingy, 1))
    print("mutation alone: keep %.1f, limit of those who have one %.1f, forget %.2f, never %.2f, always %.2f" % (
        (w.KEEP - 1) / 2, w.LIMIT[:-1].mean(), w.FORGET.mean(), 1 / len(w.LIMIT), 1 / len(w.LIMIT)))
    print("close kin among new pairs, per ecology and arm: %.4f to %.4f" % tuple(f(d["kin"] for a in all_.values() for d in a.values()) for f in (min, max)))
