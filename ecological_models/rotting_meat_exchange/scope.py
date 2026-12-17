"""Theory screen before registering: everybody has one fixed type; a few newborns get another. Who has more births in a lifetime?
Nothing is inherited and nothing evolves here: each newborn's type is drawn anew.

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.scope
"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import world as w

SEEDS, DAYS, SHARE = range(980000, 980004), 1_000_000, 0.01


def newcomers(k, l, f):
    return {"same": (k, l, f), "never": (k, 0, f), "half-hearted": (k + 5, l, f), "keeps 1 level more": (k + 1, l, f),
            "stricter": (k, l - 1, f), "more lenient": (k, l + 1, f), "always": (k, 9, f), "forgets more": (k, l, f + 2)}


def one(a):
    eco, limit, shuffled, seed = a
    home = (1, limit, 2)
    new = newcomers(*home) if limit else {"same": home, **{f"limit {i}": (1, i, 2) for i in (1, 2, 3)}}
    cast = np.array([(0, *home)] + [(SHARE, *t) for t in new.values()], float)
    cast[0, 0] = 1 - cast[1:, 0].sum()
    pop = w.population(200, home, seed)
    _, days, _, tally = w.run(pop, 200, eco, DAYS, seed, shuffled=shuffled, cast=cast)
    assert days == DAYS
    r = tally[:, 1] / tally[:, 0]
    return dict(eco=eco, limit=limit, shuffled=shuffled, seed=seed, **{n: r[i + 1] / r[0] for i, n in enumerate(new)})


if __name__ == "__main__":
    out = Path(__file__).with_name("data") / "scope.json"
    assert not out.exists(), out
    out.parent.mkdir(exist_ok=True)
    w.run(w.population(200, w.START, 1), 200, w.ECOLOGIES[0], 10, 1)
    with ProcessPoolExecutor(28) as pool:
        a = list(pool.map(one, [(e, l, s, x) for e in w.ECOLOGIES for l in (0, 1, 2, 3, 4) for s in (False, True) for x in SEEDS]))
    out.write_text(json.dumps(a, default=float, indent=0))
    for l in (1, 2, 3, 4, 0):
        for s in (False, True):
            z = [r for r in a if r["limit"] == l and r["shuffled"] == s]
            names = [k for k in z[0] if k not in ("eco", "limit", "shuffled", "seed")]
            print(f"\nresidents: limit {l}{', shuffled' if s else ''} | births in a lifetime, residents = 1:", ", ".join(names))
            for e in w.ECOLOGIES:
                v = [r for r in z if r["eco"] == e]
                print(e, "  ".join("%.2f" % np.mean([r[k] for r in v]) for k in names), "| largest se %.3f" % max(np.std([r[k] for r in v], ddof=1) / len(v) ** .5 for k in names))
