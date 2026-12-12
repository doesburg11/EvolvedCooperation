"""Final-parameter checks (gauss sd=1, B=2.5, M-W0 = m0 = 0.325). Single-type / fixed-income computations only."""
import sys, time
import numpy as np
from multiprocessing import Pool
from lineage2 import growth
from world import simulate, summary

M0 = 0.325

def lam(I):
    g = growth(I - M0, 2.5, "gauss", 1.0, npop=400_000, burn=80, T=250, seed=int(abs(I) * 1000) + 7)
    return I, g

def world(args):
    a, n0, m, seed = args
    b0 = 0.142
    o = simulate(a=a, n0=n0, m0=M0, sd=1.0, B=2.5, m=m, eps=0.015 * b0 / 0.31, conflict="S", T=4400, seed=seed, burn=200,
                 record_groups=True)
    s = summary(o)
    n = o["n_g"][2200:]
    s.update(a=a, n0=n0, m=m, seed=seed, n_occ=float(n[n > 0].mean()), n_sd=float(n[n > 0].std()), min_occ=float(o["occ"].min()),
             extinct_at=o.get("extinct_at"))
    return s

if __name__ == "__main__":
    what = sys.argv[1]
    with Pool(24) as pool:
        if what == "lam":
            Is = [-0.35, -0.15, 0.0, 0.05, 0.10, 0.1445, 0.20, 0.23, 0.24, 0.25, 0.26, 0.27, 0.30, 0.35, 0.45, 0.50, 0.65, 0.90]
            print("fixed grass income I (net of punishment) -> growth/period, births, mean E   [m0=0.325, sd=1, B=2.5]")
            for I, (l, b, mE) in pool.map(lam, Is):
                print(f"  I={I:+.4f}  lambda={l:+.4f}  births={b:.4f}  deaths={b - (np.exp(l) - 1):.4f}  meanE={mE:.3f}")
        if what == "sizes":
            tasks = [(a, n0, m, s) for n0 in (16, 64) for a in (0.25, 0.45) for m in (0.01,) for s in range(3)]
            tasks += [(a, 32, 0.05, s) for a in (0.25, 0.45) for s in range(2)]
            for r in pool.map(world, tasks):
                print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
