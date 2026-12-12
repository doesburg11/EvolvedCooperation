"""Reference group sizes 8 and 64 (patch capacity scales with n0; floor = one meal = 1/(2 n0)): single-type populations only."""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool
T = 11700; EPS = 0.015 * 0.0531 / 0.31
def job(a):
    kind, n0, seed, Gmin, m = a
    t0 = time.time()
    o = simulate(N=128, n0=n0, start=kind, m=m, eps=EPS, T=T, seed=seed, init_E="u0B", Gmin=Gmin)
    h = slice(T // 2, T)
    Tend = o.get('extinct_at')
    if Tend is not None and Tend < T // 2:
        return f"{kind} n0={n0} floor={Gmin:.4f} m={m} seed={seed}: POPULATION EXTINCT at {Tend}; ext events {o['ext_events']} secs {time.time()-t0:.1f}"
    return (f"{kind} n0={n0} floor={Gmin:.4f} m={m} seed={seed}: extinct_at {Tend}; mean total {o['n'][h].mean():.0f} ({o['n'][h].mean()/128:.2f} per patch; min {o['n'][200:].min():.0f}); occupancy {o['occ'][h].mean():.3f} (min {o['occ'][200:].min():.3f}); "
            f"births/ind/period {o['births'][h].sum()/o['n'][h].sum():.4f}; group extinctions {o['ext_events']}; conflicts {o['conflicts']}; floor hits {o['floor']}; secs {time.time()-t0:.1f}")
if __name__ == "__main__":
    tasks = []
    for n0 in (8, 64):
        for kind in ("allC", "allD"):
            tasks += [(kind, n0, 900200 + s, 1.0 / (2 * n0), 0.01) for s in range(2)]
    # n0 = 32: floor sensitivity of the over-grazer population, and dispersal 0.05
    tasks += [("allD", 32, 900300, g, 0.01) for g in (1 / 256, 1 / 16)]
    tasks += [("allC", 32, 900300, 1 / 16, 0.01)]
    tasks += [("allD", 32, 900301, 1 / 64, 0.05), ("allC", 32, 900301, 1 / 64, 0.05)]
    tasks += [("allD", 32, 900302, 1 / 64, 0.01), ("allC", 32, 900302, 1 / 64, 0.01)]
    with Pool(6) as pool:
        for r in pool.imap(job, tasks):
            print(r, flush=True)
