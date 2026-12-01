"""Exploratory probe for the rung 9 (births into free space) screen, not registered: in rung 8's fixed-size model
(N = 500, f = 1, lam 0.5, starvation theta 1), the share of births that budgets cannot fund ("unfunded", filled by the
fixed-size fallback) as a proxy for the vacancy rate rung 9 would have, at birth costs kappa 1-4, both arms.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung9_free_space.probe_vacancy

Seeds 9300-9303 (outside every registered block), 1,500 generations, statistics over generations 501-1,500.
Proxy caveat: with real vacancies the population shrinks, so food per individual rises (2,000 units over fewer
individuals) and births per slot change; this fixed-size proxy ignores that feedback.
"""

from concurrent.futures import ProcessPoolExecutor
from itertools import product

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation import model as M

N, GENS = 500, 1500
KAPPAS = (1.0, 2.0, 3.0, 4.0)


def probe(args):
    kappa, arm, seed = args
    out = M.run(0.8, 0.5, 0.1, 0.02, 0.001, (0.1, 0.8, 0.1), arm, seed, gens=GENS, n=N, pe=0.75, r=0.5,
                memory=True, lam=0.5, kappa=kappa, food=N, starve=True, theta=1.0)
    counts, fhist = out[0], out[6]
    late = slice(500, GENS)
    funded = fhist[late, 0, :].sum(axis=1)
    unfunded = fhist[late, 1, :].sum(axis=1)
    vac = unfunded / (funded + unfunded)
    coop = 1 - counts[501:, 0] / N
    return kappa, arm, seed, float(vac.mean()), float(np.percentile(vac, 90)), float(coop.mean()), float(coop[-1])


def main():
    jobs = list(product(KAPPAS, (M.TEST, M.SHUFFLED), range(9300, 9304)))
    with ProcessPoolExecutor(16) as ex:
        res = list(ex.map(probe, jobs))
    print("| kappa | arm | mean unfunded share of births (gens 501-1500) | 90th pct per generation | mean cooperators | final cooperators |")
    print("| --- | --- | --- | --- | --- | --- |")
    for kappa, arm in product(KAPPAS, (M.TEST, M.SHUFFLED)):
        rs = [r for r in res if r[0] == kappa and r[1] == arm]
        name = "test" if arm == M.TEST else "shuffled"
        print(f"| {kappa:g} | {name} | {np.mean([r[3] for r in rs]):.3f} | {np.mean([r[4] for r in rs]):.3f} | "
              f"{np.mean([r[5] for r in rs]):.3f} | {[round(r[6], 3) for r in rs]} |")


if __name__ == "__main__":
    main()
