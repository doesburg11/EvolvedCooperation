"""A short evolving trial (PREREG3.md): does giving last when a life holds 25 to 43 gifts instead of 2 to 4?

    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.long_lives pilot
    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.long_lives trial --out <folder>
    ./.conda/bin/python -m ecological_models.rotting_meat_exchange.long_lives describe --out <folder>     (made after the verdict)

The world of the corrected screen, with body stores four times as large. Everything that happens per day stays as it was; a life lasts about
eleven times as long. Other deaths are ten times rarer, so that they remain as small a part of all deaths as before.
"""
import argparse
import gzip
import json
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import screen as s
from ecological_models.rotting_meat_exchange import world as w

SIZE = 4
DAYS, STRETCH, SEEDS = 10 * s.DAYS, 10 * s.STRETCH, 10       # ten times the days: about as many lifetimes as in the screen
# carcasses a day that feed 200 never-givers; with 0.1% other deaths: the extra food of 1% in the screen, times SIZE / 10 (pilot: 200 to 201)
SUPPLY = {(P, mu): w.SUPPLY[P, 1, 0.0] + (w.SUPPLY[P, 1, 0.01] - w.SUPPLY[P, 1, 0.0]) * SIZE / 10 * (mu > 0) for P in (20, 40) for mu in (0.0, 0.001)}
ECOLOGIES = [(P, 1, mu, sep) for P, mu in SUPPLY for sep in w.SEPARATE]      # the 8 with the best prospects
#       start, shuffled, mutation, days
ARMS = {"memory": (w.START, False, s.MUTATION, DAYS), "shuffled": (w.START, True, s.MUTATION, DAYS),
        "all give": (w.START, False, 0.0, DAYS // 10), "none give": (w.NEVER, False, 0.0, DAYS // 10)}      # references, nothing evolves
ENOUGH, GO = 6, 4                                            # of 10 runs; of 8 ecologies


def live(kind, eco, days, seed, window, size=SIZE, mutation=0.0, shuffled=False, supply=None):
    P, half, mu, sep = eco
    pop = w.population(200, kind, seed)
    pop[:200, w.X] = np.random.default_rng(seed).integers(size * w.NEWBORN, size * w.BIRTH, 200)
    n, lived, o, _ = w.live(pop, 200, days, window, P, w.EAT, float(half), supply or SUPPLY[P, mu], mu, sep, w.FAIL, w.UNSEEN,
                            mutation, shuffled, False, w.NOBODY, seed, size)
    return pop[:n], lived, o


def evolve(a):
    """As `screen.evolve`."""
    eco, arm, seed = a
    start, shuffled, mutation, days = ARMS[arm]
    number = 50_000_000 + 10_000 * ECOLOGIES.index(eco) + 100 * list(ARMS).index(arm) + seed
    pop, lived, o = live(start, eco, days, number, days // 100, mutation=mutation, shuffled=shuffled)
    z, limited, deaths = np.maximum(o[:, 0], 1), np.maximum(o[:, 0] - o[:, 9], 1), np.maximum(o[:, 4], 1)
    series = dict(taken=o[:, 2] / np.maximum(o[:, 1], 1), N=o[:, 0] / (days // 100), cheaters=o[:, 12] / z, never=o[:, 8] / z, always=o[:, 9] / z,
                  kin=o[:, 14] / np.maximum(o[:, 13], 1), keep=o[:, 7] / z, limit=o[:, 11] / limited, forget=o[:, 10] / z, life=o[:, 0] / deaths, gifts=o[:, 2] / deaths)
    return dict(eco=eco, arm=arm, seed=seed, full=lived == days, **{k: v.tolist() for k, v in series.items()},
                types=pop[:, [w.K, w.L, w.F]].tolist())


def judge(runs):
    """Criteria 1, 2 and 6 of level 2 (PREREG.md) for one ecology, with 6 of 10 runs for 16 of 20. runs: arm -> list of runs."""
    if not all(r["full"] for a in ("all give", "none give") for r in runs[a]):
        return {"giving lasts": False, "more foragers": False, "control loses it": False}
    m = lambda arm, k: np.mean([s.judged(r[k]).mean() for r in runs[arm]])
    full = m("all give", "taken")
    return {"giving lasts": sum(s.lasts(r, full) for r in runs["memory"]) >= ENOUGH,
            "more foragers": bool(m("memory", "N") >= s.MORE * m("none give", "N")),
            "control loses it": sum(s.lost(r, full) for r in runs["shuffled"]) >= ENOUGH}


def decide(crit):
    """crit: ecology -> criteria. All three must hold in at least GO ecologies."""
    met = sum(all(c.values()) for c in crit.values())
    return met, "GO ON" if met >= GO else "STOP"


def trial(out):
    out.mkdir(parents=True)                                  # fails if it exists: nothing is overwritten
    live(w.START, ECOLOGIES[0], 10, 1, 10)
    clock = time.time()
    with ProcessPoolExecutor(s.WORKERS) as pool:
        runs = list(pool.map(evolve, [(e, a, x) for a in ARMS for e in ECOLOGIES for x in range(SEEDS)]))
    crit = {e: judge({a: [r for r in runs if (r["eco"], r["arm"]) == (e, a)] for a in ARMS}) for e in ECOLOGIES}
    met, word = decide(crit)
    (out / "runs.json").write_text(json.dumps([{k: np.round(v, 5).tolist() if isinstance(v, list) and k != "types" else v for k, v in r.items()} for r in runs]))  # judged unrounded
    (out / "verdict.json").write_text(json.dumps(dict(verdict=word, met=met, criteria=[dict(eco=e, **c) for e, c in crit.items()]), indent=1))
    for e, c in crit.items():
        print("  ", e, ", ".join(f"{k}: {'yes' if v else 'no'}" for k, v in c.items()))
    print(f"{word}: all three met in {met} of {len(crit)} ecologies ({GO} needed); {time.time() - clock:.0f} s")


def measure(a):
    size, eco, kind, seed, supply = a
    _, lived, o = live(kind, eco, 600_000, seed, 60_000, size, supply=supply)
    o = o[4:].sum(0)
    return lived == 600_000, o[0] / 360_000, o[0] / o[4], o[2] / o[4], o[0] / o[13] / 2


def pilot():
    """Fixed types only: how long is a life, how many gifts does it hold, and does the food feed 200 never-givers?"""
    jobs = []
    for size in (1, 2, 3, 4):
        for P, half, mu, sep in ECOLOGIES:
            extra = (w.SUPPLY[P, 1, 0.01] - w.SUPPLY[P, 1, 0.0]) * (mu > 0)
            eco = (P, half, 10 * mu if size == 1 else mu, sep)
            jobs += [(size, eco, kind, x, w.SUPPLY[P, 1, 0.0] + extra * (1 if size == 1 else size / 10)) for kind in (w.NEVER, w.START) for x in (970000, 970001)]
    live(w.START, ECOLOGIES[0], 10, 1, 10)
    with ProcessPoolExecutor(s.WORKERS) as pool:
        r = list(pool.map(measure, jobs))
    print("size, ecology, type | all runs lasted, foragers, days of life, gifts per life, days per partnership (or waiting time)")
    for i in range(0, len(jobs), 2):
        print(*jobs[i][:2], "start" if jobs[i][2] == w.START else "never", "|", all(x[0] for x in r[i:i + 2]), "%.0f %.0f %.1f %.0f" % tuple(np.mean([x[1:] for x in r[i:i + 2]], 0)))


def describe(folder):
    """What evolved, next to the same ecologies of the corrected screen (other deaths ten times as frequent there). Judges nothing."""
    new, old = {}, {}
    for r in json.loads((folder / "runs.json").read_text()):
        new.setdefault((tuple(r["eco"]), r["arm"]), []).append(r)
    with gzip.open(Path(__file__).with_name("data") / "screen_corrected" / "runs.jsonl.gz", "rt") as f:
        for r in map(json.loads, f):
            old.setdefault((tuple(r["eco"]), r["arm"]), []).append(r)
    screen = dict(zip(ECOLOGIES, [e for e in w.ECOLOGIES if e[1] == 1 and e[0] >= 20]))
    m = lambda v, k: np.mean([s.judged(r[k]).mean() for r in v])
    print("giving (start type = 1), foragers (never-givers = 0), cheaters, never-givers, stingy among those with a limit above 0, always-givers, keep, limit, forget, close kin")
    for e in ECOLOGIES:
        print(e)
        for name, runs, x in (("long", new, e), ("screen", old, screen[e])):
            for arm in ("memory", "shuffled"):
                v = runs[x, arm]
                c, n = m(v, "cheaters"), m(v, "never")
                print("   %-6s %-8s %.2f %+.0f%% | %.2f %.2f %.2f %.2f | %.1f %.1f %.2f | %.4f" % (name, arm, m(v, "taken") / m(runs[x, "all give"], "taken"), 100 * m(v, "N") / m(runs[x, "none give"], "N") - 100,
                      c, n, (c - n) / (1 - n), m(v, "always"), m(v, "keep"), m(v, "limit"), m(v, "forget"), m(v, "kin")), "| gifts per life %.1f" % m(v, "gifts") if "gifts" in v[0] else "")
        full, v = m(new[e, "all give"], "taken"), new[e, "memory"]
        above = [s.judged(r["taken"]) >= s.LASTS * full for r in v]
        few = [s.judged(r["cheaters"]).mean() <= s.CHEATERS for r in v]
        held = [s.lasts(r, full, cheaters=False) for r in v]
        print("   memory runs of 10: giving bar held %d, few cheaters %d, both (criterion 1) %d | stretches of 50 above the giving bar: %s; %d runs end above it" % (
            sum(held), sum(few), sum(s.lasts(r, full) for r in v), [int(a.sum()) for a in above], sum(a[-1] for a in above)))
    for sep in w.SEPARATE:
        v = [r for e in ECOLOGIES if e[3] == sep for r in new[e, "memory"]]
        print(f"memory, parting {sep}, first ten stretches of 100,000 days:", ", ".join("%s %s" % (k, np.round(np.mean([r[k][:10] for r in v], 0), 2)) for k in ("taken", "keep", "limit", "never")))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=("pilot", "trial", "describe"))
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.stage != "pilot" and not a.out:
        p.error("needs --out")
    pilot() if a.stage == "pilot" else trial(a.out) if a.stage == "trial" else describe(a.out)
