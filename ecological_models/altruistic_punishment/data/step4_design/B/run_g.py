import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=220, precision=3, suppress=True)
print("initial transient, all-restrainer population, 128 isolated patches of 32, grass 0.5; total population (4096 at start):")
for init in ("uniform", "u0B", "lattice", "stationary", 1.25):
    o = simulate(N=128, start="allC", m=0.0, eps=0.0, T=400, seed=3, init_E=init, record_groups=True)
    n = o['n']
    print(f"  init {init}: max in first 100 periods {n[:100].max():.0f}, min in first 200 {n[:200].min():.0f}, mean 300-400 {n[300:].mean():.0f}, smallest group in first 200: {o['ng'][:200].min()}, largest {o['ng'][:200].max()}, extinctions {o['ext_events']}")
print("same, all-over-grazer population started at its fixed point (26 members, grass 0.278) and at the reference state (32, 0.5):")
for init in ("uniform", "stationary"):
    for n_init, G0 in ((26, 0.2778), (32, 0.5)):
        o = simulate(N=128, start="allD", m=0.01, eps=0.0026, T=600, seed=3, init_E=init, record_groups=True, n_init=n_init, G0=G0)
        n = o['n']
        print(f"  init {init}, n={n_init}, G0={G0}: max first 100 {n[:100].max():.0f}, min first 300 {n[:300].min():.0f}, occupancy min first 300 {o['occ'][:300].min():.3f}, mean n 400-600 {n[400:].mean():.0f}")
