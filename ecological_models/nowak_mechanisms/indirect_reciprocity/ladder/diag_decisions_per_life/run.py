"""How often must behaviour be seen, and how often must help be decided, for helping by reputation to last? Rung 17a2's
model, unchanged, with a lower observation chance o or fewer, larger acts k (PREREGISTRATION.md).

    .conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_decisions_per_life.run
"""
from __future__ import annotations

import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import run as base

SEEN = (0.5, 0.2, 0.1, 0.05, 0.02, 0.01, 0.005, 0.001)
FEWER = (5, 2, 1)
RUNS = {"test": 20, "shuffled": 10}
SEED0 = 7000
HOLDS, FAILS, CONTROL_MAX = 16, 4, 2
WORKERS = 28
OUT = Path(__file__).parent / "data"


def values() -> list[tuple]:
    return [(o, base.K) for o in SEEN] + [(base.O, k) for k in FEWER]


def simulate(o, k, arm, seed, gens=base.GENS):
    return model.run(base.Q, o, base.E, base.A, base.CONDITIONS["main"][0], base.MAIN, base.ARMS[arm], seed, gens=gens, n=base.N, k=k, b=base.B_,
                     c=base.C_, s=base.S_, pe=base.P_EMP, r=base.R_REP, memory=base.MEMORY, lam=base.LAM, kappa=base.KAPPA, food=base.FOOD,
                     starve=base.STARVE, theta=base.THETA, free_space=base.FREE_SPACE, space=base.SPACE, grid=base.GRID, ro=base.RO,
                     fcap=base.FCAP, share=base.SHARE, forage=base.FORAGE, pdeath=base.PDEATH, catch=base.CATCH, genes=base.GENES,
                     sigma=base.SIGMA, rand_place=base.RAND_PLACE)


def one(task) -> dict:
    o, k, arm, seed = task
    x = simulate(o, k, arm, seed)
    counts, stats, stats_g1, fshist, obshist, unhist = x[0], x[2], x[3], x[9], x[13], x[15]
    genestate, ghist = x[17], x[18]
    if stats[0] + stats_g1[0] != 0:
        raise ValueError("stored-view mismatch")
    early, late, _ = base.gene_endpoints(genestate)
    window = genestate[base.WIN[0]:base.WIN[1] + 1]
    births = int(fshist[:, 5].sum())
    intended = int(ghist[:, 5].sum())
    return {"o": o, "k": k, "arm": arm, "seed": seed, "extinct_at": int(x[10]), "g_early": early, "g_late": late,
            "b_late": None if np.isnan(window).any() else float(window[:, 1].mean()), "n_late": float(counts[base.WIN[0]:, 2].mean()),
            "births": births, "decisions_per_birth": float(stats[2] + stats_g1[2]) / births, "reports_per_birth": float(obshist[:, 1].sum()) / births,
            "unable": float(unhist.sum() + ghist[:, 4].sum()) / max(intended, 1)}


def kept(r) -> bool:
    return r["g_early"] is not None and r["g_late"] is not None and r["g_early"] >= base.ENDPOINT and r["g_late"] >= base.ENDPOINT


def grade(n) -> str:
    return "holds" if n >= HOLDS else "fails" if n <= FAILS else "between"


def threshold(grades) -> str:
    """Grades from the highest value down."""
    if grades[0] != "holds":
        return "unclear"
    if "fails" not in grades:
        return "no threshold" if set(grades) == {"holds"} else "unclear"
    return "threshold" if set(grades[grades.index("fails"):]) == {"fails"} else "unclear"


def judge(rows) -> dict:
    table = []
    for o, k in values():
        cell = {a: [r for r in rows if (r["o"], r["k"], r["arm"]) == (o, k, a)] for a in RUNS}
        for a, n in RUNS.items():
            if sorted(r["seed"] for r in cell[a]) != list(range(SEED0, SEED0 + n)):
                raise ValueError(f"incomplete: {o} {k} {a}")
        n = {a: sum(map(kept, cell[a])) for a in RUNS}

        def mean(a, q, cell=cell):
            x = [r[q] for r in cell[a] if r[q] is not None]
            return float(np.mean(x)) if x else None

        table.append({"o": o, "k": k, "kept": n["test"], "grade": grade(n["test"]), "kept_shuffled": n["shuffled"],
                      "control_ok": n["shuffled"] <= CONTROL_MAX,
                      **{f"{q}{'' if a == 'test' else '_shuffled'}": mean(a, q) for a in RUNS for q in
                         ("g_late", "b_late", "n_late", "reports_per_birth", "decisions_per_birth", "unable")}})
    seen, fewer = table[: len(SEEN)], table[len(SEEN):]
    reading = threshold([x["grade"] for x in seen])
    place = None
    if reading == "threshold":
        i = [x["grade"] for x in seen].index("fails")
        j = max(q for q in range(i) if seen[q]["grade"] == "holds")
        place = {"holds_at": {q: seen[j][q] for q in ("o", "reports_per_birth")}, "fails_at": {q: seen[i][q] for q in ("o", "reports_per_birth")}}
    if not all(x["control_ok"] for x in seen):
        reading, place = "invalid: shuffled reputations kept helping too", None
    g = [x["grade"] for x in fewer]
    if not all(x["control_ok"] for x in fewer):
        acts = "invalid: shuffled reputations kept helping too"
    elif set(g) == {"holds"}:
        acts = "helping also holds with fewer, larger acts"
    else:
        acts = "helping is sensitive to fewer, larger acts" if g[-1] == "fails" else "unclear"
    return {"seen": reading, "place": place, "controls_ok": all(x["control_ok"] for x in table),
            "fewer_acts": acts, "table": table}


def main() -> None:
    OUT.mkdir(exist_ok=False)
    todo = [(o, k, a, SEED0 + i) for o, k in values() for a, n in RUNS.items() for i in range(n)]
    order = np.random.default_rng(1).permutation(len(todo))
    rows, t0 = [], time.time()
    with ProcessPoolExecutor(WORKERS) as pool, (OUT / "results.jsonl").open("w") as f:
        for n, job in enumerate(as_completed([pool.submit(one, todo[i]) for i in order]), 1):
            try:
                r = job.result()
            except BaseException:
                pool.shutdown(wait=False, cancel_futures=True)  # no further runs after a failure
                raise
            rows.append(r)
            f.write(json.dumps(r) + "\n")
            f.flush()
            if n % 10 == 0:
                print(f"{n}/{len(todo)} runs, {(time.time() - t0) / 60:.1f} min", flush=True)
    v = judge(rows)
    (OUT / "verdict.json").write_text(json.dumps(v, indent=1))
    print("done; seen:", v["seen"], "; fewer acts:", v["fewer_acts"])


if __name__ == "__main__":
    main()
