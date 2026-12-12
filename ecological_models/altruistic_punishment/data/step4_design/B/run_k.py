"""Recovery of a restrainer group after fission (half the members), single type, isolated patches."""
import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=200, precision=2, suppress=True)
for n_init, G0, lab in ((16, 0.5, "half group on its own patch (grass 0.5)"), (16, 0.28, "half group on a conquered over-grazed patch (grass 0.28)"), (16, 1.0, "half group on an empty, ungrazed patch")):
    o = simulate(N=512, start="allC", m=0.0, eps=0.0, T=200, G0=G0, n_init=n_init, seed=8, record_groups=True, init_E="stationary")
    ng = o['ng'].astype(float); Gg = o['Gg']
    t28 = np.array([np.argmax(ng[:, g] >= 28) if (ng[:, g] >= 28).any() else 200 for g in range(512)])
    print(f"{lab}: mean size at periods 0,5,10,20,30,40,60,100: {ng[[0,5,10,20,30,40,60,100]].mean(axis=1)}; mean grass: {Gg[[0,5,10,20,30,40,60,100]].mean(axis=1)}; "
          f"median periods to 28 members {np.median(t28):.0f}; extinct by 200: {(ng[-1]==0).mean():.3f}; smallest size seen (mean of group minima) {ng.min(axis=0).mean():.1f}")
