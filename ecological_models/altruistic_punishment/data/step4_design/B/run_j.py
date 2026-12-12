"""Type-neutral reference (aD = aC, no punishment; labels C/D/P mutate at 0.02 per birth): is V1 (mean D in 0.30-0.37) safe at T = 11,700?"""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool
T = 11700; EPS = 0.015 * 0.0532 / 0.31
def job(a):
    start, seed = a
    t0 = time.time()
    o = simulate(N=128, start=start, aD=0.25, m=0.01, mu_b=0.02, eps=EPS, T=T, seed=seed, init_E="u0B")
    h = slice(T // 2, T); e = slice(T - T // 10, T)
    return start, seed, o['fD'][h].mean(), o['fD'][e].mean(), o['fP'][h].mean(), o['fC'][h].mean(), o['births'][h].sum() / o['n'][h].sum(), time.time() - t0, o['fD'][T // 8: T // 4].mean()
if __name__ == "__main__":
    tasks = [("neutral3", 910000 + i) for i in range(12)] + [("neutral3_foothold", 920000 + i) for i in range(12)]
    with Pool(6) as pool:
        res = pool.map(job, tasks)
    for st in ("neutral3", "neutral3_foothold"):
        r = [x for x in res if x[0] == st]
        fD = np.array([x[2] for x in r]); fDe = np.array([x[3] for x in r]); fP = np.array([x[4] for x in r]); fC = np.array([x[5] for x in r])
        print(f"{st}: D second half mean {fD.mean():.4f} (sd over seeds {fD.std(ddof=1):.4f}, range {fD.min():.3f}-{fD.max():.3f}); last tenth mean {fDe.mean():.4f} (sd {fDe.std(ddof=1):.4f}, range {fDe.min():.3f}-{fDe.max():.3f}); "
              f"P {fP.mean():.4f}, C {fC.mean():.4f}; D in periods T/8-T/4: {np.mean([x[8] for x in r]):.4f}; births/ind/period {np.mean([x[6] for x in r]):.4f}; secs/run {np.mean([x[7] for x in r]):.1f}")
