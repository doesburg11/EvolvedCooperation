"""Pilot before registering: is the world viable, and do neutral trials finish? Everybody in a population has the same fixed type;
no mutation, no mixing of types, so it says nothing about which type wins.

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.pilot
"""
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import world as w

TYPES = {"never": w.NEVER, "start": w.START, "limit 1": (1, 1, 2), "limit 3": (1, 3, 2), "limit 5": (1, 5, 2), "always": (1, 9, 2),
         "half-hearted": (6, 2, 2), "keeps a carcass": (10, 2, 2)}
SEEDS, DAYS, TRIALS, LAST = range(990000, 990004), 200_000, 2_000, 3_000_000


def fixed(a):
    eco, name, shuffled, seed = a
    pop = w.population(200, TYPES[name], seed)
    n, days, o, _ = w.run(pop, 200, eco, DAYS, seed, window=10_000, shuffled=shuffled)
    o = o[2:].sum(0)
    return dict(eco=eco, type=name, shuffled=shuffled, seed=seed, full=days == DAYS, N=o[0] / (DAYS - 20_000), taken=o[2] / max(o[1], 1),
                chances=o[1] / o[0], life=o[0] / o[4], gifts_per_life=o[2] / o[4], eaten=o[6] / o[5] / eco[0], kin=o[14] / o[13])


def neutral(a):
    """One marked forager in a settled population of its own type, followed until everybody or nobody descends from it."""
    eco, seed = a
    start = w.population(200, w.START, seed)
    n0, _, _, _ = w.run(start, 200, eco, 5_000, seed)
    r = np.random.default_rng(seed)
    won = open_ = days = 0
    t = time.time()
    for k in range(TRIALS):
        pop = start.copy()
        pop[r.integers(n0), w.TAG] = 1
        n, d, _, _ = w.run(pop, n0, eco, LAST, int(r.integers(2**31)), stop=True)
        tagged = pop[:n, w.TAG].sum()
        won, open_, days = won + (tagged == n), open_ + (0 < tagged < n), max(days, d)
    return dict(eco=eco, seed=seed, n=int(n0), won=int(won), undecided=int(open_), longest=int(days), seconds=time.time() - t)


if __name__ == "__main__":
    out = Path(__file__).with_name("data") / "pilot.json"
    assert not out.exists(), out
    out.parent.mkdir(exist_ok=True)
    w.run(w.population(200, w.START, 1), 200, w.ECOLOGIES[0], 10, 1)
    with ProcessPoolExecutor(28) as pool:
        a = list(pool.map(fixed, [(e, t, s, x) for e in w.ECOLOGIES for t in TYPES for s in (False, True) for x in SEEDS]))
        b = list(pool.map(neutral, [(e, x) for e in w.ECOLOGIES for x in SEEDS]))
    out.write_text(json.dumps(dict(fixed=a, neutral=b), default=float, indent=0))
    print("runs that did not last:", sum(not r["full"] for r in a), "of", len(a))
    for s in (False, True):
        print("\nshuffled" if s else "\nown partner's debt", "| N, share of chances taken, per ecology")
        for e in w.ECOLOGIES:
            z = {t: [r for r in a if r["eco"] == e and r["type"] == t and r["shuffled"] == s] for t in TYPES}
            print(e, "  ".join(f"{t}: {np.mean([r['N'] for r in v]):.0f} {np.mean([r['taken'] for r in v]):.2f}" for t, v in z.items()),
                  "| life %.0f gifts/life %.1f chances/day %.3f" % tuple(np.mean([r[k] for r in z["start"]]) for k in ("life", "gifts_per_life", "chances")))
    print("\npairs formed between parent and child or siblings: %.4f to %.4f" % tuple(f(r["kin"] for r in a) for f in (min, max)))
    print("\nneutral marker: took over, of expected, undecided, longest (days), seconds per 1000 trials")
    for e in w.ECOLOGIES:
        v = [r for r in b if r["eco"] == e]
        print(e, sum(r["won"] for r in v), "%.0f" % sum(TRIALS / r["n"] for r in v), sum(r["undecided"] for r in v), max(r["longest"] for r in v),
              "%.1f" % (1000 * np.mean([r["seconds"] for r in v]) / TRIALS))
