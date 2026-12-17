"""Before and after the corrected screen (PREREG2.md).

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.steps rule --out <folder>
        Entry check 6: follow small steps in the traits until none pays. Is giving left there? Run before the screen.
    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.steps newcomers --screen <folder> --rule <folder> --out <folder>
        Does cheating still pay in the populations that evolved? And was the rule right?

`evaluate` follows `scope.py`: everybody has one fixed type, a few newborns get another, and births in a lifetime are compared.
"""
import argparse
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import world as w

DAYS, SEEDS, SHARE = 1_000_000, 12, 0.02                     # seeds per set; share of newborns per neighbouring type
TRAITS = ("keep", "limit", "forget")
LEVEL = {"from givers": "level 2", "from never-givers": "level 1"}
#         start, traits that may change
JUDGED = {"from givers": (w.START, (0, 1, 2)), "from never-givers": (w.NEVER, (0, 1, 2))}
REPORTED = {f"only {name}": (w.START, (i,)) for i, name in enumerate(TRAITS)}
NEWCOMERS = [x for x in s.INVASIONS[2] if x != "always"]


def around(t):
    """The types one level away in one trait: (trait, type)."""
    return [(i, (*t[:i], t[i] + d, *t[i + 1:])) for i in range(3) for d in (-1, 1) if 0 <= t[i] + d < w.LEVELS[i]]


def number(eco, t, seed):
    return 2_000_000 + 1_000_000 * w.ECOLOGIES.index(eco) + 1000 * (t[0] * 80 + t[1] * 8 + t[2]) + seed


def evaluate(a):
    """Births in a lifetime of each neighbouring type while rare, residents = 1. The first newcomer is of the residents' own type (a check)."""
    eco, t, seed = a
    cast = np.array([(0, *t), (SHARE, *t)] + [(SHARE, *x) for _, x in around(t)], float)
    cast[0, 0] = 1 - cast[1:, 0].sum()
    pop = w.population(200, t, number(eco, t, seed))
    _, days, o, tally = w.run(pop, 200, eco, DAYS, number(eco, t, seed), cast=cast)
    assert days == DAYS, (eco, t, seed)
    r = tally[:, 1] / tally[:, 0]
    return dict(eco=eco, type=t, seed=seed, N=o[0, 0] / DAYS, births=(r[1:] / r[0]).tolist())


def giving(a):
    """Share of chances to give that are taken where everybody is of type t, after the first tenth."""
    eco, t, seed = a
    pop = w.population(200, t, number(eco, t, 500 + seed))
    _, days, o, _ = w.run(pop, 200, eco, DAYS, number(eco, t, 500 + seed), window=DAYS // 10)
    assert days == DAYS, (eco, t, seed)
    return o[1:, 2].sum() / o[1:, 1].sum()


def pays(runs, t, traits):
    """The neighbour with most births, if its advantage is above 1 / (number of foragers), where selection outweighs chance. Else None."""
    gain = np.mean([r["births"][1:] for r in runs], axis=0) - 1
    best = max(((g, x) for g, (i, x) in zip(gain, around(t)) if i in traits), key=lambda y: y[0])
    return best[1] if best[0] > 1 / np.mean([r["N"] for r in runs]) else None


def follow(ecologies, paths, do):
    """Step by step to the neighbour that pays most, until none pays or the path is back at an earlier type. do: evaluates a list of (ecology, type).
    Returns (ecology, path) -> types on the way and the types it ends in (several if it walks in a circle)."""
    way = {(e, p): [paths[p][0]] for e in ecologies for p in paths}
    end, seen = {}, {}
    while len(end) < len(way):
        todo = list(dict.fromkeys((e, v[-1]) for (e, p), v in way.items() if (e, p) not in end and (e, v[-1]) not in seen))
        seen.update(zip(todo, do(todo)))
        for (e, p), v in way.items():
            if (e, p) in end:
                continue
            new = pays(seen[e, v[-1]], v[-1], paths[p][1])
            if new is None:
                end[e, p] = [v[-1]]
            elif new in v:
                end[e, p] = v[v.index(new):]
            else:
                v.append(new)
    return {k: (way[k], end[k]) for k in way}


def left(ends, path, share):
    """Is cooperation left at the end? As criterion 1 of the screen: at least half the giving of the start type and, starting from givers,
    no cheaters. In a circle: in every type of it. share: type -> giving, relative to the start type."""
    return all(share[t] >= s.LASTS and (path == "from never-givers" or (t[1] > 0 and t[0] < w.STINGY)) for t in ends)


def advice(counts):
    """counts: ecologies in which cooperation is left, one number per set of runs. The screen needs ROBUST of them."""
    few = [c < s.ROBUST for c in counts]
    return "stop" if all(few) else "unclear" if any(few) else "go on"


def right(word, lasted):
    """Did the rule foresee the screen? lasted: ecologies in which giving lasted there (criterion 1)."""
    return "undecided" if word == "unclear" else "right" if (word == "stop") == (lasted < s.ROBUST) else "wrong"


def rule(out):
    clock = time.time()
    result = []
    with ProcessPoolExecutor(s.WORKERS) as pool, open(out / "evaluations.jsonl", "w") as f:
        for k, paths in enumerate((JUDGED | REPORTED, JUDGED)):                  # the judged paths twice, with independent runs
            def do(todo):
                r = list(pool.map(evaluate, [(e, t, x) for e, t in todo for x in range(k * SEEDS, (k + 1) * SEEDS)]))
                f.writelines(json.dumps(x) + "\n" for x in r)
                f.flush()
                print(f"set {k + 1}: {len(todo)} types evaluated, {time.time() - clock:.0f} s", flush=True)
                return [r[i:i + SEEDS] for i in range(0, len(r), SEEDS)]

            walked = follow(w.ECOLOGIES, paths, do)
            types = list(dict.fromkeys([(e, w.START) for e in w.ECOLOGIES] + [(e, t) for (e, _), (_, end) in walked.items() for t in end]))
            g = list(pool.map(giving, [(e, t, 4 * k + x) for e, t in types for x in range(4)]))
            level = {a: float(np.mean(g[4 * i:4 * i + 4])) for i, a in enumerate(types)}
            for (e, name), (way, end) in walked.items():
                share = {t: level[e, t] / level[e, w.START] for t in end}
                result.append(dict(set=k + 1, eco=e, path=name, way=way, end=end, giving=float(np.mean(list(share.values()))), left=left(end, name, share)))
    (out / "paths.json").write_text(json.dumps(result))
    count = {p: [sum(r["left"] for r in result if r["path"] == p and r["set"] == k) for k in (1, 2) if k == 1 or p in JUDGED] for p in JUDGED | REPORTED}
    said = {LEVEL[p]: advice(count[p]) for p in JUDGED}
    (out / "rule.json").write_text(json.dumps(dict(left=count, rule=said), indent=1))
    print("ecologies in which cooperation is left, of 24, per set:", count, "\nthe rule says:", said, f"\ndone, {time.time() - clock:.0f} s")


def finals(folder):
    """The populations at the end of the memory runs of a screen."""
    out = {}
    with open(folder / "runs.jsonl") as f:
        for r in map(json.loads, f):
            if r["arm"] == "memory":
                assert r["full"] and (tuple(r["eco"]), r["seed"]) not in out
                out[tuple(r["eco"]), r["seed"]] = r["final"]
    assert set(out) == {(e, x) for e in w.ECOLOGIES for x in range(s.SEEDS)}
    return out


def criteria(inv):
    """Criteria 3 to 5 of level 2 as registered for the screen, for every ecology."""
    by = {}
    for x in inv:
        by.setdefault(tuple(x["eco"]), {}).setdefault(x["name"], []).append(x)
    assert all(len(v) == len(NEWCOMERS) and [x["seed"] for x in y] == list(range(s.SEEDS)) for v in by.values() for y in v.values())
    return [dict(eco=e, **s.second_stage(v, 2)) for e, v in by.items()]


def newcomers(out, screen, said):
    last = finals(screen)
    clock = time.time()
    with ProcessPoolExecutor(s.WORKERS) as pool:
        inv = list(pool.map(s.invade, [(e, 2, name, x, last[e, x]) for e in w.ECOLOGIES for name in NEWCOMERS for x in range(s.SEEDS)]))
    (out / "newcomers.json").write_text(json.dumps(inv))
    crit = criteria(inv)
    verdict, word = json.loads((screen / "verdict.json").read_text()), json.loads((said / "rule.json").read_text())["rule"]
    lasted = {v: sum(c["giving lasts"] for c in verdict[v]["criteria"]) for v in LEVEL.values()}
    was = {v: right(word[v], lasted[v]) for v in LEVEL.values()}
    (out / "summary.json").write_text(json.dumps(dict(rule=word, lasted=lasted, rule_was=was, criteria=crit), indent=1))
    for k in list(crit[0])[1:]:
        print(f"{k}: {sum(c[k] for c in crit)} of 24")
    print("undecided trials: at most", max(x["undecided"] for x in inv))
    print("the rule said", word, "| giving lasted in", lasted, "| the rule was", was, f"\ndone, {time.time() - clock:.0f} s")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=("rule", "newcomers"))
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--screen", type=Path)
    p.add_argument("--rule", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True)                                # fails if it exists: nothing is overwritten
    w.run(w.population(200, w.START, 1), 200, w.ECOLOGIES[0], 10, 1)
    rule(a.out) if a.stage == "rule" else newcomers(a.out, a.screen, a.rule)


if __name__ == "__main__":
    main()
