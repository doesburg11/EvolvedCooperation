"""Population-level allowed checks at the planned settings (T = 11,700, eps = 0.00257, floor 1/64):
 A. all-restrainer population (128 patches, dispersal, conflict by size with fission), no mutation: turnover, sizes, extinctions.
 B. all-over-grazer population, same: persistence, occupancy.
 C. type-neutral three-label population (aD = aC, mutation 0.02 per birth): D share drift, runtime.
Seeds are scratch seeds (900000+), not the registered ones."""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool

T = 11700; EPS = 0.015 * 0.0531 / 0.31

def job(args):
    kind, seed, init = args
    t0 = time.time()
    if kind == "allC":
        o = simulate(N=128, start="allC", m=0.01, eps=EPS, T=T, seed=seed, record_groups=True, init_E=init)
    elif kind == "allD":
        o = simulate(N=128, start="allD", m=0.01, eps=EPS, T=T, seed=seed, record_groups=True, init_E=init)
    else:
        o = simulate(N=128, start="neutral3", aD=0.25, m=0.01, mu_b=0.02, eps=EPS, T=T, seed=seed, record_groups=True, init_E=init)
    Tend = o.get('extinct_at', T)
    h = slice(T // 2, T); e = slice(T - T // 10, T)
    ng = o['ng'][T // 2:].astype(float); Gg = o['Gg'][T // 2:]
    occn = ng[ng > 0]
    res = dict(kind=kind, seed=seed, extinct_at=o.get('extinct_at'), n=o['n'][h].mean(), nmin=o['n'][h].min(), nmax=o['n'][h].max(),
               occ=o['occ'][h].mean(), occmin=o['occ'][200:].min(), G=o['G'][h].mean(),
               Gw=float((ng * Gg).sum() / ng.sum()),
               b=o['births'][h].sum() / o['n'][h].sum(), size_occ=occn.mean(), size_sd=occn.std(), size_min=occn.min(), size_max=o['ng'].max(),
               ext=o['ext_events'], conflicts=o['conflicts'], colon=o['colonisations'], floor=o['floor'],
               fD=o['fD'][h].mean(), fD_end=o['fD'][e].mean(), fP=o['fP'][h].mean(), fC=o['fC'][h].mean(),
               fD_q=o['fD'][T // 4: T // 2].mean(), init_boom=o['n'][:60].max(), init_trough=o['n'][:200].min(),
               secs=time.time() - t0)
    if kind in ("allC", "allD") and seed == 900000:
        np.savez_compressed(f"pop_{kind}.npz", ng=o['ng'][T // 2::7], Gg=o['Gg'][T // 2::7])
    return res

if __name__ == "__main__":
    tasks = [("allC", 900000 + i, "uniform") for i in range(3)] + [("allD", 900000 + i, "uniform") for i in range(5)] + [("neutral3", 900100 + i, "uniform") for i in range(6)]
    with Pool(6) as pool:
        for r in pool.imap(job, tasks):
            print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
