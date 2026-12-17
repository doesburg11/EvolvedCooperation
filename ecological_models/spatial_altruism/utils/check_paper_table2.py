"""Compare the steady-state model with Table 2 of Mitteldorf & Wilson (2000).

Table 2 gives, for fifteen settings with empty sites, the benefit at which
neither type wins ("stalemate": both coexist for many generations, or each
prevails equally often). This script runs the model at 0.7 to 1.3 times that
benefit and prints who is in the majority, or left alone, after up to 4,000
generations. Both types start with about equal numbers, so the larger one at the
end is the one that gained. That is a rougher measure than the paper's.

Usage (about 7 minutes on 30 cores), from the repository root:
    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.spatial_altruism.utils.check_paper_table2
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor

from ecological_models.spatial_altruism.altruism_model import AltruismModel, make_params

# eta (harshness), xi (disease), cost, stalemate benefit in the paper
TABLE_2 = [
    (0.80, 0.2, 0.01, 0.0395),
    (0.80, 0.2, 0.03, 0.1225),
    (0.80, 0.2, 0.1, 0.428),
    (0.80, 0.2, 0.3, 1.35),
    (0.80, 0.2, 1.0, 4.61),
    (0.90, 0.2, 0.01, 0.0295),
    (0.90, 0.2, 0.03, 0.088),
    (0.90, 0.2, 0.1, 0.3465),
    (0.90, 0.2, 0.3, 1.21),
    (0.90, 0.2, 1.0, 4.47),
    (0.95, 0.1, 0.01, 0.027),
    (0.95, 0.1, 0.03, 0.084),
    (0.95, 0.1, 0.1, 0.389),
    (0.95, 0.1, 0.3, 1.36),
    (0.95, 0.1, 1.0, 4.51),
]
MULTIPLES = (0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1, 1.2, 1.3)


def run(task: tuple) -> tuple[int, float, int, int]:
    row, multiple, seed, steps, size = task
    eta, xi, cost, benefit = TABLE_2[row]
    model = AltruismModel(
        make_params(
            dict(
                model_variant="steady_state", width=size, height=size, torus=True,
                altruistic_probability=1 / 3, selfish_probability=1 / 3,
                benefit_from_altruism=multiple * benefit, cost_of_altruism=cost,
                harshness=eta, disease=xi, seed=seed,
            )
        )
    )
    for step in range(steps):
        if not model.go():
            break
        if step % 25 == 0:
            altruists, selfish, _ = model.counts()
            if altruists == 0 or selfish == 0:
                break
    altruists, selfish, _ = model.counts()
    return row, multiple, altruists, selfish


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, default=8)
    parser.add_argument("--steps", type=int, default=4000)
    parser.add_argument("--size", type=int, default=200)
    parser.add_argument("--workers", type=int, default=30)
    args = parser.parse_args()

    tasks = [
        (row, multiple, seed, args.steps, args.size)
        for multiple in sorted(MULTIPLES, reverse=True)
        for row in range(len(TABLE_2))
        for seed in range(args.seeds)
    ]
    with ProcessPoolExecutor(args.workers) as pool:
        results = list(pool.map(run, tasks))

    print("Runs in which altruists are the majority (in brackets: alone left),")
    print("then the same for selfish individuals, per multiple of the paper's benefit")
    for row, (eta, xi, cost, benefit) in enumerate(TABLE_2):
        print(f"eta {eta}, xi {xi}, cost {cost}, paper's stalemate benefit {benefit}")
        for multiple in MULTIPLES:
            cells = [(a, s) for r, m, a, s in results if (r, m) == (row, multiple)]
            print(
                f"   x{multiple:<5} altruists {sum(a > s for a, s in cells)} "
                f"({sum(a > 0 and s == 0 for a, s in cells)})   "
                f"selfish {sum(s > a for a, s in cells)} "
                f"({sum(s > 0 and a == 0 for a, s in cells)})   of {len(cells)}"
            )


if __name__ == "__main__":
    main()
