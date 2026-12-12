import sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary

def job(args):
    name, a, G0, e0, M, seed, T = args
    o = simulate(N=256, K=32, a=(a, a, a), W0=1.0, M=M, Bp=2.5, m=0.0, eps=0.0, T=T, seed=seed, G0=G0,
                 e0_mode=e0, record_groups=True)
    s = summary(o, 256, burn=500)
    ng = o["n_g"]
    ext_t = np.argmax(ng == 0, axis=0); ext_t = ext_t[(ng == 0).any(0)]
    return (name, G0, e0, M, seed, round(s["n_mean"], 2), round(s["G_mean"], 3), round(s["b"], 4),
            round(s["n_sd_between"], 2), "peak200", round(float(ng[:200].mean(1).max()), 1),
            "min300", round(float(ng[:300].mean(1).min()), 1), "ext_before300", int((ext_t < 300).sum()),
            "ext_after300", int((ext_t >= 300).sum()), "ration", o["ration"], "deficit", round(s["deficit"], 3))

if __name__ == "__main__":
    jobs = []
    for name, a in (("C", 0.25), ("D", 0.45)):
        for G0 in (1.0, 0.5):
            for e0 in ("upper", "tent", "newborn"):
                jobs.append((name, a, G0, e0, 1.25, 3, 3000))
    t0 = time.time()
    with Pool(12) as p:
        for r in p.imap(job, jobs):
            print(*r, flush=True)
    print("secs", round(time.time() - t0, 1))
