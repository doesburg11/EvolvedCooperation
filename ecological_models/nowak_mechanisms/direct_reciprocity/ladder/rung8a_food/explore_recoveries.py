"""Exploratory, not registered: rerun rung 8a's unconditional-sharing arm for the 4 seeds in which reciprocators came
back (1032, 1047, 1084, 1099) and 2 seeds in which they did not, saving a thinned history.

Uses the registered configuration (`run.model_config("unconditional", seed)`) at the run commit's code, so each
rerun must reproduce its row in `data/rung8a_replicates.csv` (final shares checked at the end).

Saved every SAMPLE_EVERY steps, after the step's replacement: strategy shares, the step's cooperation rate (history
entry, before replacement), and per strategy the mean delta S and the share with S < kappa.

Run from the repo root:
    ./.conda/bin/python -m ecological_models.nowak_mechanisms.direct_reciprocity.ladder.rung8a_food.explore_recoveries
"""

from __future__ import annotations

import csv
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from . import run
from ..rung7b_birth_cost.model import N_STRATEGIES

RECOVERED_SEEDS = [1032, 1047, 1084, 1099]
COMPARISON_SEEDS = [1000, 1001]
SAMPLE_EVERY = 100
OUT = Path(__file__).resolve().parent / "data" / "explore_recoveries.npz"
CSV = Path(__file__).resolve().parent / "data" / "rung8a_replicates.csv"
NAMES = ("ALLC", "ALLD", "TFT", "GTFT", "WSLS")


def rerun(seed: int) -> dict:
    cfg = run.model_config("unconditional", seed)
    model = run.ARM_CLASS["unconditional"](cfg)
    kappa = float(cfg["birth_cost"])
    steps = int(cfg["simulation_steps"])
    n_samples = steps // SAMPLE_EVERY
    share = np.zeros((n_samples, N_STRATEGIES))
    mean_ds = np.full((n_samples, N_STRATEGIES), np.nan)
    barred = np.full((n_samples, N_STRATEGIES), np.nan)
    coop = np.zeros(n_samples)
    for t in range(steps):
        metrics = model.step()
        if (t + 1) % SAMPLE_EVERY == 0:
            i = (t + 1) // SAMPLE_EVERY - 1
            strategy = np.asarray(model.strategy)
            store = np.asarray(model.store)
            coop[i] = float(metrics["mean_cooperation_rate"])
            for k in range(N_STRATEGIES):
                mask = strategy == k
                share[i, k] = mask.mean()
                if mask.any():
                    mean_ds[i, k] = model.leak * store[mask].mean()
                    barred[i, k] = (store[mask] < kappa).mean()
    final = model.history[-1]
    return {"seed": seed, "share": share, "mean_ds": mean_ds, "barred": barred, "coop": coop,
            "final": {n: float(final[f"{n}_frequency"]) for n in NAMES}}


def main() -> None:
    seeds = RECOVERED_SEEDS + COMPARISON_SEEDS
    with Pool(len(seeds)) as pool:
        results = pool.map(rerun, seeds)
    with CSV.open() as f:
        rows = {int(r["seed"]): r for r in csv.DictReader(f) if r["arm"] == "unconditional"}
    for res in results:
        for n in NAMES:
            recorded = float(rows[res["seed"]][f"final_{n}_frequency"])
            if abs(res["final"][n] - recorded) > 1e-12:
                raise RuntimeError(f"seed {res['seed']}: {n} {res['final'][n]} does not reproduce {recorded}")
    np.savez_compressed(
        OUT, seeds=np.array(seeds), recovered=np.array([s in RECOVERED_SEEDS for s in seeds]),
        sample_every=SAMPLE_EVERY, names=np.array(NAMES),
        share=np.stack([r["share"] for r in results]), mean_ds=np.stack([r["mean_ds"] for r in results]),
        barred=np.stack([r["barred"] for r in results]), coop=np.stack([r["coop"] for r in results]))
    print(f"[explore] all {len(seeds)} reruns reproduce their recorded final shares; wrote {OUT}")


if __name__ == "__main__":
    main()
