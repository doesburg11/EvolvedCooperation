"""Run the Gavrilets (2012) toy check: step 0 (engine check) and step 1 (pair-bonding arms).

Run from the repository root:

    ./.conda/bin/python -m pair_bonding.gavrilets2012.run

The amended step 0 runs first and its verdict is written; step 1 runs only if it is met
(README.md).
Every run writes one .npz file under data/<step>/ and is skipped if that file already exists.
"""

from multiprocessing import Pool
from pathlib import Path

import numpy as np

from pair_bonding.gavrilets2012 import analyze
from pair_bonding.gavrilets2012 import config as C
from pair_bonding.gavrilets2012.model import simulate

DATA = Path(__file__).parent / "data"

# The first engine check ("engine", 4,000 generations) was not met on 2026-12-08 and is kept as
# data. The amended check runs first; step 1 runs only if it is met.
STEPS = ("engine_amended", "main")


def jobs(step):
    out = []
    if step in ("engine", "engine_amended"):
        for arm, extra in C.ENGINE_ARMS.items():
            for p_init in C.ENGINE_P_INITS:
                for seed in C.ENGINE_SEEDS:
                    params = analyze.engine_params(step, arm, p_init)
                    out.append((step, f"{arm}_pinit{p_init}", seed, params))
    elif step == "main":
        for arm, extra in C.MAIN_ARMS.items():
            for seed in C.MAIN_SEEDS:
                out.append((step, arm, seed, dict(C.MAIN_BASE, **extra)))
    else:
        raise ValueError(step)
    return out


def saved_params(q):
    """Every setting of a run, as stored in its file and checked again by analyze.py."""
    return dict(q, G=C.G, mu=C.MU, mut_w=C.MUT_W, record_every=C.RECORD_EVERY)


def run_one(job):
    step, arm, seed, q = job
    path = DATA / step / f"{arm}_seed{seed}.npz"
    if path.exists():
        return str(path)
    rec_t, rec_p_rank, rec_f, rec_B, rec_P, filled, male_p, fem_f = simulate(
        seed, C.G, q["N"], q["alpha"], q["beta"], q["gamma"], q["sigma"], q["omega"], q["eps"],
        C.MU, C.MUT_W, q["generations"], C.RECORD_EVERY, q["rank_dependent"], q["f_evolves"],
        q["p_init"], q["f_init"])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp.npz")
    # Final allele values as 20-bin histograms on [0, 1]: one row per rank for the provisioning
    # locus (alleles carried by males), one row for the faithfulness locus (carried by females).
    hist_p = np.stack([np.histogram(male_p[:, :, :, r], bins=20, range=(0.0, 1.0))[0]
                       for r in range(q["N"])])
    hist_f = np.histogram(fem_f, bins=20, range=(0.0, 1.0))[0]
    np.savez_compressed(
        tmp, t=rec_t, p_rank=rec_p_rank, f=rec_f, B=rec_B, P=rec_P, filled=filled,
        final_hist_p=hist_p, final_hist_f=hist_f,
        arm=arm, seed=seed, **{f"param_{k}": v for k, v in saved_params(q).items()})
    tmp.rename(path)
    return str(path)


if __name__ == "__main__":
    simulate(0, 4, 4, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 1e-3, 0.05, 2, 1, True, True, 0.0, 0.0)  # compile once
    with Pool(C.WORKERS) as pool:
        for step in STEPS:
            for done in pool.imap_unordered(run_one, jobs(step)):
                print(done, flush=True)
            verdict = analyze.write_verdict(step)
            if step != "main" and not verdict["met"]:
                print("Engine check not met: step 1 is not run.", flush=True)
                break
