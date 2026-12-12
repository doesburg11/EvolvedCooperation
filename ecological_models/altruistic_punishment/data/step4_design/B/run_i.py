"""Fast life history (B = 1.0, E0 = 0.5; step-3 time scale: eps = 0.015, T = 2000): single-type populations only."""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool
def job(a):
    kind, seed, B, T, eps, iso = a
    o = simulate(N=128, start=kind, m=0.0 if iso else 0.01, eps=0.0 if iso else eps, T=T, seed=seed, init_E="u0B", B=B, E0=B / 2, record_groups=True)
    h = slice(T // 2, T)
    ng = o['ng'][T // 2:].astype(float)
    occn = ng[ng > 0]
    Tend = o.get('extinct_at')
    if Tend is not None:
        alive = o['ng'] > 0
        last = np.array([np.max(np.nonzero(alive[:, g])[0]) if alive[:, g].any() else -1 for g in range(128)])
        return f"{kind} B={B} iso={iso} seed={seed}: ALL GROUPS EXTINCT by {Tend}; group lifetime median {np.median(last):.0f}, mean {last.mean():.0f}"
    return (f"{kind} B={B} iso={iso} T={T} eps={eps} seed={seed}: mean total {o['n'][h].mean():.0f}; occupancy {o['occ'][h].mean():.3f} (min {o['occ'][100:].min():.3f}); size occupied {occn.mean():.2f} sd {occn.std():.2f}; "
            f"births/ind/period {o['births'][h].sum()/o['n'][h].sum():.4f}; group extinctions {o['ext_events']}; floor hits {o['floor']}; n-weighted G {(ng*o['Gg'][T//2:]).sum()/ng.sum():.4f}")
if __name__ == "__main__":
    tasks = [("allC", 1, 1.0, 4000, 0.015, True), ("allD", 1, 1.0, 4000, 0.015, True),
             ("allC", 2, 1.0, 2000, 0.015, False), ("allD", 2, 1.0, 2000, 0.015, False), ("allD", 3, 1.0, 2000, 0.015, False),
             ("allC", 4, 0.75, 2000, 0.015, False), ("allC", 5, 1.25, 2000, 0.015, False), ("allC", 6, 0.875, 2000, 0.015, False)]
    with Pool(6) as pool:
        for r in pool.imap(job, tasks):
            print(r, flush=True)
