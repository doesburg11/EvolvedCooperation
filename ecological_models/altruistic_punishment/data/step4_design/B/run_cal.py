"""Dry run of the proposed calibration stage (scratch seeds 930000+, scratch code; the registered stage reruns it with the real code)."""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool
def cal1(seed):
    T = 6000
    o = simulate(N=128, start="allC", m=0.0, eps=0.0, T=T, seed=seed, init_E="u0B", record_groups=True)
    s = slice(1000, T)
    ng = o['ng'][s].astype(float); Gg = o['Gg'][s]
    return dict(births=o['births'][s].sum(), indper=o['n'][s].sum(), Gw=(ng * Gg).sum() / ng.sum(), size=ng.mean(), ext=o['ext_events'], minsize=ng.min(), floor=o['floor'])
def cal3(a):
    seed, T, eps = a
    o = simulate(N=128, start="allD", m=0.01, eps=eps, T=T, seed=seed, init_E="u0B")
    return dict(extinct=o.get('extinct_at'), occmin=o['occ'][200:].min(), occmean=o['occ'][T // 2:].mean(), n=o['n'][T // 2:].mean(), nmin=o['n'].min(), nmin_t=int(o['n'].argmin()), ext=o['ext_events'])
if __name__ == "__main__":
    with Pool(5) as pool:
        r1 = pool.map(cal1, [930000 + i for i in range(5)])
        b0 = sum(r['births'] for r in r1) / sum(r['indper'] for r in r1)
        print("Cal-1 per seed b:", [round(r['births'] / r['indper'], 5) for r in r1])
        print(f"Cal-1: b0 = {b0:.5f}; member-weighted grass {np.mean([r['Gw'] for r in r1]):.4f}; members per patch {np.mean([r['size'] for r in r1]):.2f}; group extinctions {sum(r['ext'] for r in r1)}; smallest group {min(r['minsize'] for r in r1)}; floor hits {sum(r['floor'] for r in r1)}")
        T = int(100 * np.ceil(6.2 / b0)); eps = 0.015 * b0 / 0.31
        print(f"Cal-2: T = {T}; eps4 = {eps:.6f}; conflicts per patch per generation {eps / b0:.4f}; generations in the run {T * b0:.0f}")
        r3 = pool.map(cal3, [(930100 + i, T, eps) for i in range(5)])
        for r in r3: print("Cal-3:", {k: (round(float(v), 3) if v is not None and not isinstance(v, int) else v) for k, v in r.items()})
