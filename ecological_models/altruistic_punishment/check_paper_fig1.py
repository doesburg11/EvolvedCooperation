"""Compare step 1 with Figure 1 of Boyd, Gintis, Bowles & Richerson (2003).

The paper has no table of these values. PAPER holds the curves of its Figure 1,
read from the printed figure (a: no punishment, b: with punishment), for three
conflict rates. The model is run at the same rates and at twice those rates.

Not registered: a check after the fact (2026-12-17), new seeds.

Usage (about 1 minute on 30 cores), from the repository root:
    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.altruistic_punishment.check_paper_fig1
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ecological_models.altruistic_punishment.model import Params, simulate

SIZES = (4, 8, 16, 32, 64, 128, 256)
RATES = (0.0075, 0.015, 0.03, 0.06)
# (punishment, conflict rate): share of cooperation at group sizes 4, 8, 16, ...
PAPER = {
    (False, 0.0075): (0.63, 0.37, 0.14, 0.10),
    (False, 0.015): (0.76, 0.57, 0.20, 0.10, 0.08),
    (False, 0.03): (0.87, 0.77, 0.49, 0.11, 0.09, 0.09, 0.08),
    (True, 0.0075): (0.81, 0.82, 0.77, 0.69, 0.47, 0.16, 0.07),
    (True, 0.015): (0.87, 0.88, 0.86, 0.83, 0.80, 0.64, 0.55),
    (True, 0.03): (0.93, 0.93, 0.93, 0.92, 0.89, 0.79, 0.66),
}


def run(task: tuple) -> tuple[bool, float, int, float]:
    punishment, rate, size, seed = task
    off = {} if punishment else dict(p=0.0, k=0.0)
    result = simulate(Params(n=size, eps=rate, **off), seed)
    return punishment, rate, size, result["coop"]  # periods 1,001-2,000


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=10)
    parser.add_argument("--first-seed", type=int, default=100)
    parser.add_argument("--workers", type=int, default=30)
    args = parser.parse_args()

    seeds = range(args.first_seed, args.first_seed + args.seeds)
    tasks = [(p, r, n, s) for p in (False, True) for r in RATES for n in SIZES for s in seeds]
    with ProcessPoolExecutor(args.workers) as pool:
        results = list(pool.map(run, tasks, chunksize=4))

    mean = {
        (p, r): np.array([np.mean([c for q, e, m, c in results if (q, e, m) == (p, r, n)]) for n in SIZES])
        for p in (False, True)
        for r in RATES
    }
    print("group sizes:", SIZES)
    for (punishment, rate), paper in PAPER.items():
        paper = np.array(paper)
        print(f"{'punishment' if punishment else 'no punishment'}, conflict rate {rate}")
        print("   paper, read from Figure 1 ", np.round(paper, 2))
        for label, used in (("same rate", rate), ("twice the rate", 2 * rate)):
            model = mean[punishment, used][: len(paper)]
            print(f"   model, {label:<15}", np.round(model, 2),
                  f" mean abs. difference {np.mean(np.abs(model - paper)):.3f}")


if __name__ == "__main__":
    main()
