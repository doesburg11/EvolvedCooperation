import sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary

def job(args):
    label, kw = args
    o = simulate(record_groups=True, **kw)
    N = kw["N"]
    s = summary(o, N, burn=1000)
    ng = o["n_g"]
    ext_t = np.argmax(ng == 0, axis=0); ext_t = ext_t[(ng == 0).any(0)]
    m200 = ng[:200].mean(1)
    return (label, "n", round(float(s["n_mean"]), 2), "G", round(float(s["G_mean"]), 3), "b", round(float(s["b"]), 4),
            "sd_n", round(float(s["n_sd_between"]), 2), "peak<200", round(float(m200.max()), 1), "at", int(m200.argmax()),
            "min<300", round(float(ng[:300].mean(1).min()), 1), "at", int(ng[:300].mean(1).argmin()),
            "ext<300", int((ext_t < 300).sum()), "ext>=300", int((ext_t >= 300).sum()), "of", N, "ration", o["ration"])

if __name__ == "__main__":
    base = dict(N=256, K=32, W0=1.0, M=1.2687, Bp=2.5, m=0.0, eps=0.0, mu_b=0.0, T=4000, seed=21)
    jobs = []
    for nm, a in (("restrainer", 0.25), ("over-grazer", 0.45)):
        jobs.append((f"registered start (G0=0.5, tent) {nm}", dict(base, a=(a,) * 3, G0=0.5, e0_mode="tent")))
        jobs.append((f"literal step-3 start (G0=1, E uniform between post-birth level and threshold) {nm}",
                     dict(base, a=(a,) * 3, G0=1.0, e0_mode="upper")))
        # alternative NOT chosen: all food from grass (W0=0), store scaled so the energy walk per unit M is the same
        jobs.append((f"alternative W0=0, M=0.2562, B=0.5 {nm}",
                     dict(base, a=(a,) * 3, W0=0.0, M=0.2562, Bp=0.5, G0=0.5, e0_mode="tent")))
        jobs.append((f"alternative W0=0, M=0.2562, B=1.0 {nm}",
                     dict(base, a=(a,) * 3, W0=0.0, M=0.2562, Bp=1.0, G0=0.5, e0_mode="tent")))
        jobs.append((f"alternative W0=0, M=0.2562, B=2.5 {nm}",
                     dict(base, a=(a,) * 3, W0=0.0, M=0.2562, Bp=2.5, G0=0.5, e0_mode="tent")))
        # no luck at all: deterministic equal incomes
        jobs.append((f"no luck (xi=1) {nm}", dict(base, a=(a,) * 3, G0=0.5, e0_mode="tent", luck="none", M=1.25)))
    with Pool(12) as p:
        for r in p.imap(job, jobs):
            print(*r, flush=True)
