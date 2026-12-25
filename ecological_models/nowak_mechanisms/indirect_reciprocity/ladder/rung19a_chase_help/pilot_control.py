"""Rung 19a, positive control for the pilot (run 2026-12-25 after pilot_evolve.py; RESULTS.md section 2): the same pilot harness
with the chase rule off (ch = None, rung 17c's rule), 12 standing (T) runs, 150,000 states from no helping, seeds 9900-9911.
Prints seed, first state at which the 1,000-state mean of G reached 0.9 (None if never), and mean G over the last 5,000 states.
Output as run: data/pilot_control.txt.
"""

import numpy as np
from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import pilot_evolve as P


def job(i):
    seed = 9900 + i
    run = CR.new_run(P.STATES)
    run["mv"] = np.zeros(CR.M.NMV)
    while run["next_block"] * CR.BLOCK < P.STATES and run["extinct_at"] < 0:
        run = CR.run_block("T", seed, run, None, states=P.STATES)
    g = np.nan_to_num(np.asarray(run["mean_g"][:P.STATES]))
    w = np.convolve(g, np.ones(1000) / 1000, mode="valid")
    est = np.flatnonzero(w >= 0.9)
    return seed, (int(est[0]) + 1000 if len(est) else None), float(g[-5000:].mean())


if __name__ == "__main__":
    with ProcessPoolExecutor(12) as ex:
        for r in ex.map(job, range(12)):
            print(*r, flush=True)
