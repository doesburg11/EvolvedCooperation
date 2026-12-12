import numpy as np, sys, time
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=200, precision=3, suppress=True)
# all-D metapopulation: 128 patches, dispersal 1% of births, no conflict / conflict by size with fission
for eps in (0.0, 0.003):
    for seed in (11, 12, 13):
        t0 = time.time()
        o = simulate(N=128, start="allD", m=0.01, eps=eps, T=6000, G0=0.5, n_init=32, seed=seed)
        Tend = o.get('extinct_at', 5999)
        s = slice(1000, Tend) if Tend > 1500 else slice(0, Tend)
        n = o['n'][s]
        print(f"allD metapop eps={eps} seed={seed}: extinct_at={o.get('extinct_at')}, mean total n {n.mean():.0f} (min {n.min():.0f}, max {n.max():.0f}), "
              f"occupancy mean {o['occ'][s].mean():.3f} min {o['occ'][s].min():.3f}, mean G {o['G'][s].mean():.3f}, "
              f"births/ind/period {o['births'][s].sum()/max(n.sum(),1):.4f}, group extinctions {o['ext_events']}, floor hits {o['floor']}, conflicts {o['conflicts']} (colonisations {o['colonisations']}), secs {time.time()-t0:.1f}")
