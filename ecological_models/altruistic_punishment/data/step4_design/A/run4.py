import sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary

def job(args):
    kind, M, seed, T = args
    if kind == "iso":      # isolated all-restrainer groups
        o = simulate(N=128, K=32, a=(0.25,) * 3, W0=1.0, M=M, Bp=2.5, m=0.0, eps=0.0, mu_b=0.0, T=T, seed=seed,
                     G0=0.5, e0_mode="tent")
    else:                  # type-neutral population: dispersal, mutation, coin conflicts
        o = simulate(N=128, K=32, a=(0.25,) * 3, W0=1.0, M=M, Bp=2.5, m=0.01, eps=0.015, mu_b=0.02, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", start="common", conflict="coin")
    s = summary(o, 128, burn=1000)
    return (kind, M, seed, round(s["n_mean"], 3), round(s["G_mean"], 4), round(s["b"], 4), round(s["n_sd_between"], 2),
            int(s["nmin"]), int(s["nmax"]), round(s["empty_frac"], 5), int(s["ext_events"]), o["ration"])

if __name__ == "__main__":
    jobs = [(k, M, s, 4000) for k in ("iso", "neutral") for M in (1.26, 1.268, 1.276) for s in (11, 12)]
    t0 = time.time()
    with Pool(12) as p:
        res = list(p.imap(job, jobs))
    for r in res:
        print(*r)
    print("secs", round(time.time() - t0, 1))
