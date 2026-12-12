"""Same allowed checks with the conflict rate left at step 3's value (eps = 0.015 per period), T = 11,700."""
import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
from multiprocessing import Pool
T = 11700; EPS = 0.015
def job(a):
    kind, seed = a
    t0 = time.time()
    kw = dict(N=128, m=0.01, eps=EPS, T=T, seed=seed, init_E="u0B", record_groups=True)
    if kind in ("allC", "allD"):
        o = simulate(start=kind, **kw)
    else:
        o = simulate(start=kind, aD=0.25, mu_b=0.02, **kw)
    h = slice(T // 2, T); e = slice(T - T // 10, T)
    ng = o['ng'][T // 2:].astype(float); Gg = o['Gg'][T // 2:]
    occn = ng[ng > 0]
    if kind in ("allC", "allD") and seed % 10 == 0:
        np.savez_compressed(f"pop15_{kind}.npz", ng=o['ng'][T // 2::7], Gg=o['Gg'][T // 2::7])
    return dict(kind=kind, seed=seed, extinct=o.get('extinct_at'), n=round(float(o['n'][h].mean())), nmin=float(o['n'].min()), occ=round(float(o['occ'][h].mean()), 3), occmin=round(float(o['occ'][200:].min()), 3),
                Gw=round(float((ng * Gg).sum() / ng.sum()), 4), G=round(float(Gg.mean()), 3), b=round(float(o['births'][h].sum() / o['n'][h].sum()), 4),
                size=round(float(occn.mean()), 2), size_sd=round(float(occn.std()), 2), ext=o['ext_events'], conflicts=o['conflicts'], colon=o['colonisations'], floor=o['floor'],
                fD=round(float(o['fD'][h].mean()), 4), fD_end=round(float(o['fD'][e].mean()), 4), fP=round(float(o['fP'][h].mean()), 4), secs=round(time.time() - t0, 1))
if __name__ == "__main__":
    tasks = [("allC", 940000 + i) for i in range(3)] + [("allD", 940010 + i) for i in range(5)] + [("neutral3", 940100 + i) for i in range(10)] + [("neutral3_foothold", 940200 + i) for i in range(10)]
    with Pool(6) as pool:
        res = pool.map(job, tasks)
    for r in res:
        if r['kind'] in ("allC", "allD"): print(r)
    for st in ("neutral3", "neutral3_foothold"):
        rr = [r for r in res if r['kind'] == st]
        fD = np.array([r['fD'] for r in rr]); fDe = np.array([r['fD_end'] for r in rr])
        print(f"{st}: D second half mean {fD.mean():.4f} (sd {fD.std(ddof=1):.4f}, range {fD.min():.3f}-{fD.max():.3f}); last tenth {fDe.mean():.4f} (sd {fDe.std(ddof=1):.4f}, range {fDe.min():.3f}-{fDe.max():.3f}); P {np.mean([r['fP'] for r in rr]):.4f}; "
              f"b {np.mean([r['b'] for r in rr]):.4f}; size {np.mean([r['size'] for r in rr]):.2f} sd {np.mean([r['size_sd'] for r in rr]):.2f}; occupancy {np.mean([r['occ'] for r in rr]):.3f}; secs {np.mean([r['secs'] for r in rr]):.1f}")
