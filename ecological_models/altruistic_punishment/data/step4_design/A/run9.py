import sys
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
    return (label, "n", round(float(s["n_mean"]), 2), "G", round(float(s["G_mean"]), 3), "b", round(float(s["b"]), 4),
            "sd_n", round(float(s["n_sd_between"]), 2), "ext<300", int((ext_t < 300).sum()),
            "ext>=300", int((ext_t >= 300).sum()), "of", N, "empty share 2nd part", round(float(s["empty_frac"]), 4))

if __name__ == "__main__":
    base = dict(N=256, K=32, W0=1.0, m=0.0, eps=0.0, mu_b=0.0, T=4000, seed=31, G0=0.5, e0_mode="tent")
    jobs = []
    # would a smaller birth cost B reach step 3's turnover (0.31)?  M roughly re-centred per B (death deficit grows with turnover)
    for Bp, M in ((1.6, 1.285), (1.0, 1.31), (0.7, 1.33)):
        for nm, a in (("restrainer", 0.25), ("over-grazer", 0.45)):
            jobs.append((f"B={Bp} M={M} isolated {nm}", dict(base, a=(a,) * 3, M=M, Bp=Bp)))
    # luck distribution sensitivity at the registered B=2.5 (isolated restrainer groups)
    for luck in ("coin", "unif"):
        jobs.append((f"luck={luck} B=2.5 M=1.2687 isolated restrainer", dict(base, a=(0.25,) * 3, M=1.2687, Bp=2.5, luck=luck)))
    with Pool(8) as p:
        for r in p.imap(job, jobs):
            print(*r, flush=True)
