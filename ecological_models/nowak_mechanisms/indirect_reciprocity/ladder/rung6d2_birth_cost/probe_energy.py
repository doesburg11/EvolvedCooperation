"""Exploratory probe for the rung 6d2 theory screen (not registered): the distribution of individual energy at
reproduction in rung 6d1's model (test arm, N = 500, mutation 0.001, lam 0.5, memory on), to choose the birth cost.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6d2_birth_cost.probe_energy

Seeds 9100-9103 (outside every registered block). Re-implements rung 6d1's `run` loop around its compiled `chunk` so
that the per-individual energies (Erep, in the layout of the generation that reproduced) can be read after each
chunk of 50 generations: 20 snapshots per seed (generations 550, 600, ..., 1,500), pooled.
"""

from concurrent.futures import ProcessPoolExecutor

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6d1_parents import model as M

N, GENS, EVERY = 500, 1500, 50
KAPPAS = (0.5, 1.0, 1.5, 2.0)


def probe(seed):
    q, o, e, a, mu, pe, r, lam = 0.8, 0.5, 0.1, 0.02, 0.001, 0.75, 0.5, 0.5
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
    pools = {"ALLC": [], "DISC": [], "ALLD": []}
    for g0 in range(0, GENS, EVERY):
        g1 = g0 + EVERY
        na, nc = M.chunk(na, nc, g0, g1, counts, audit, N, M.K, M.B, M.C, q, o, e, a, M.S, mu, M.TEST, stats,
                         stats_g1, VT, pe, n_rep, True, VT_new, lam, Ecar, Erep, esum, births, bhist)
        if g1 > 500:
            pa, pc = counts[g1 - 1]                      # layout of the generation that reproduced last
            pools["ALLD"].extend(Erep[:pa].tolist())
            pools["ALLC"].extend(Erep[pa:pa + pc].tolist())
            pools["DISC"].extend(Erep[pa + pc:].tolist())
    return pools, (N - counts[-1, 0]) / N


def main():
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(probe, range(9100, 9104)))
    print("cooperators at the end of each probe run:", [round(c, 3) for _, c in res])
    allp = {k: np.array(sum((p[k] for p, _ in res), [])) for k in ("ALLC", "DISC", "ALLD")}
    print("| Strategy | n | mean energy | 10th / 50th / 90th percentile | share below kappa = " +
          " / ".join(str(k) for k in KAPPAS) + " |")
    print("| --- | --- | --- | --- | --- |")
    for k, v in allp.items():
        if len(v) == 0:
            print(f"| {k} | 0 | – | – | – |")
            continue
        pct = np.percentile(v, [10, 50, 90])
        below = " / ".join(f"{np.mean(v < kk):.2f}" for kk in KAPPAS)
        print(f"| {k} | {len(v)} | {v.mean():.2f} | {pct[0]:.2f} / {pct[1]:.2f} / {pct[2]:.2f} | {below} |")


if __name__ == "__main__":
    main()
