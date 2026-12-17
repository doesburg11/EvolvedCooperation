"""Step 3 (PREREG3.md): arm E (random pairs) with the two gene copies added, judged by step 1's H_choice.

    ./.conda/bin/python -m pair_bonding.gavrilets2012.variants_choice

Runs go to data/variants/sum/, the verdict to data/verdict_variants_choice.json.
"""

import json
from multiprocessing import Pool

import numpy as np

from pair_bonding.gavrilets2012 import analyze
from pair_bonding.gavrilets2012 import config as C
from pair_bonding.gavrilets2012 import variants as V
from pair_bonding.gavrilets2012.model import simulate

ARM_E = "E_N8_large_variation_no_choice"
ARM_B = "B_N8_large_variation"


def job(arm, seed):
    q = dict(C.MAIN_BASE, **C.MAIN_ARMS[arm], record_every=C.RECORD_EVERY)
    return ("sum", arm, seed, dict(q, **V.VARIANTS["sum"]))


def judge(runs_e, runs_b):
    """H_choice as registered in step 1 (analyze.main_verdict)."""
    e = [analyze.tail_means(r) for r in runs_e]
    p_b = float(np.mean([analyze.tail_means(r)["p"] for r in runs_b]))
    n_low = sum(m["f"] < analyze.E_F_MAX for m in e)
    gap = p_b - float(np.mean([m["p"] for m in e]))
    return dict(n_f_low=n_low, mean_p_B=p_b, mean_p_E=p_b - gap, p_gap_to_B=gap,
                mean_f_E=float(np.mean([m["f"] for m in e])),
                H_choice_met=bool(n_low >= analyze.MAIN_MIN_SEEDS and gap >= analyze.E_P_GAP),
                seeds=[dict(p=m["p"], f=m["f"], paired_male_share=m["P"], p_rank=m["p_rank"],
                            ranks_above_half_at_end=int((r["p_rank"][-1] > 0.5).sum()),
                            highest_f=float(r["f"].max())) for m, r in zip(e, runs_e)])


if __name__ == "__main__":
    simulate(0, 4, 4, 1.0, 3.0, 0.5, 1.0, 1.0, 0.05, 1e-3, 0.05, 2, 1, True, True, 0.0, 0.0, True)
    with Pool(len(C.MAIN_SEEDS)) as pool:
        for done in pool.imap_unordered(V.run_one, [job(ARM_E, s) for s in C.MAIN_SEEDS]):
            print(done, flush=True)
    result = judge([V.load(job(ARM_E, s)) for s in C.MAIN_SEEDS],
                   [V.load(job(ARM_B, s)) for s in C.MAIN_SEEDS])
    (analyze.DATA / "verdict_variants_choice.json").write_text(json.dumps(result, indent=1) + "\n")
    print(json.dumps(result, indent=1))
