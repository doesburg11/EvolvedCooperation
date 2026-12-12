import numpy as np, time, sys
sys.path.insert(0, '.')
from s4 import simulate
PY = None
def summ(name, o, burn):
    n = o['ng'][burn:].astype(float); G = o['Gg'][burn:]
    occ = n > 0
    tot_n = o['n'][burn:]
    b = o['births'][burn:].sum() / tot_n.sum(); d = o['deaths'][burn:].sum() / tot_n.sum()
    print(f"{name}: mean n/group {n.mean():.2f} (sd over group-periods {n.std():.2f}, CV {n.std()/n.mean():.3f}), "
          f"min {n.min():.0f} max {n.max():.0f}; mean G {G.mean():.4f} sd {G.std():.4f} min {G.min():.3f}; "
          f"n-weighted G {(n*G).sum()/n.sum():.4f}; births/ind/period {b:.4f}, deaths {d:.4f}; "
          f"floor hits {o['floor']}; ext events {o['ext_events']}; occupancy end {o['occ'][-1]:.3f}")
    return n, G

T = 20000; burn = 2000
for start, G0, n_init in (("allC", 0.5, 32), ("allD", 0.5, 32)):
    t0 = time.time()
    o = simulate(N=128, start=start, m=0.0, eps=0.0, T=T, G0=G0, n_init=n_init, seed=1, record_groups=True)
    n, G = summ(f"isolated {start}", o, burn)
    print(f"   secs {time.time()-t0:.1f}")
    np.savez_compressed(f"iso_{start}.npz", ng=o['ng'][burn::5], Gg=o['Gg'][burn::5])
    # autocorrelation of group size (cycles?)
    x = n[:, :32] - n[:, :32].mean(axis=0)
    ac = [float((x[:-lag]*x[lag:]).mean()/ (x*x).mean()) for lag in (1, 2, 5, 10, 20, 40, 80, 160)]
    print("   autocorr of group size at lags 1,2,5,10,20,40,80,160:", np.round(ac, 3))
    cc = float(np.corrcoef(n.ravel(), G.ravel())[0,1])
    print("   corr(n, G) same period:", round(cc, 3))
