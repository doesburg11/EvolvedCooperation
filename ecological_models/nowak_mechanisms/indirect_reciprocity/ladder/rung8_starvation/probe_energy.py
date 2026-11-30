"""Exploratory probe for the rung 8 (starvation) theory screen, not registered: individual energy at reproduction
(Erep, pre-cost) and after paying for births (Epost) in rung 7's model (test arm, N = 500, f = 1, lam 0.5, kappa 1),
per strategy, to choose a starvation threshold.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung8_starvation.probe_energy

Seeds 9200-9203 (outside every registered block). Rung 7's compiled chunk, read every 50 generations from 550 to
1,500 (20 snapshots per seed, pooled). Food F = N (f = 1).
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food import model as M

N, GENS, EVERY = 500, 1500, 50
THETAS = (0.0, 0.5, 1.0, 1.5)


def probe(seed):
    q, o, e, a, mu, pe, r, lam, kappa = 0.8, 0.5, 0.1, 0.02, 0.001, 0.75, 0.5, 0.5, 1.0
    M._seed(seed)
    stats, stats_g1 = np.zeros(M.NST), np.zeros(M.NST)
    counts = np.empty((GENS + 1, 2), np.int64)
    audit = np.zeros((GENS, 13), np.int64)
    n_rep = int(round(r * N))
    na, nc = int(round(0.1 * N)), int(round(0.1 * N))
    counts[0] = na, nc
    VT, VT_new = np.ones((N, N), np.uint8), np.ones((N, N), np.uint8)
    Ecar, Erep, esum = np.zeros(N), np.zeros(N), np.zeros(3)
    births = np.zeros(N, np.int64)
    bhist = np.zeros((GENS, 3, 6), np.int64)
    Epost, budget, funded = np.zeros(N), np.zeros(N, np.int64), np.zeros(N, np.int64)
    fhist, food, fdhist = np.zeros((GENS, 3, 3), np.int64), np.zeros(N, np.int64), np.zeros((GENS, 3), np.int64)
    pools = {k: ([], []) for k in ("ALLC", "DISC", "ALLD")}
    for g0 in range(0, GENS, EVERY):
        g1 = g0 + EVERY
        na, nc = M.chunk(na, nc, g0, g1, counts, audit, N, M.K, M.B, M.C, q, o, e, a, M.S, mu, M.TEST, stats,
                         stats_g1, VT, pe, n_rep, True, VT_new, lam, Ecar, Erep, esum, births, bhist, kappa,
                         (Epost, budget, funded, fhist, food, N, fdhist))
        if g1 > 500:
            pa, pc = counts[g1 - 1]
            for k, sl in (("ALLD", slice(0, pa)), ("ALLC", slice(pa, pa + pc)), ("DISC", slice(pa + pc, N))):
                pools[k][0].extend(Erep[sl].tolist())
                pools[k][1].extend(Epost[sl].tolist())
    return pools, (N - counts[-1, 0]) / N


def main():
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(probe, range(9200, 9204)))
    print("cooperators at the end of each probe run:", [round(c, 3) for _, c in res])
    for j, name in ((0, "Erep (pre-cost)"), (1, "Epost (after paying for births)")):
        print(f"\n{name}")
        print("| Strategy | n | mean | 10th / 50th / 90th percentile | share below theta = " +
              " / ".join(str(t) for t in THETAS) + " |")
        print("| --- | --- | --- | --- | --- |")
        for k in ("ALLC", "DISC", "ALLD"):
            v = np.array(sum((p[k][j] for p, _ in res), []))
            if len(v) == 0:
                print(f"| {k} | 0 | – | – | – |")
                continue
            pct = np.percentile(v, [10, 50, 90])
            below = " / ".join(f"{np.mean(v < t):.3f}" for t in THETAS)
            print(f"| {k} | {len(v)} | {v.mean():.2f} | {pct[0]:.2f} / {pct[1]:.2f} / {pct[2]:.2f} | {below} |")


if __name__ == "__main__":
    main()
