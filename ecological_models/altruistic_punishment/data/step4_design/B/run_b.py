import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=200, precision=3, suppress=True)
for G0, n_init in ((0.5, 32), (0.278, 26)):
    o = simulate(N=128, start="allD", m=0.0, eps=0.0, T=3000, G0=G0, n_init=n_init, seed=2, record_groups=True)
    ng, Gg = o['ng'], o['Gg']
    print(f"allD isolated start G0={G0} n={n_init}: floor hits {o['floor']}, ext events {o['ext_events']}, extinct_at {o.get('extinct_at')}")
    print(" group 0 n :", ng[:80, 0])
    print(" group 0 G :", Gg[:80, 0])
    alive = (ng > 0)
    # time of extinction per group
    last = np.array([np.max(np.nonzero(alive[:, g])[0]) if alive[:, g].any() else -1 for g in range(128)])
    print(" extinction time quantiles (periods):", np.percentile(last, [0, 10, 50, 90, 100]), " still alive at end:", int((ng[min(2999, len(ng)-1)]>0).sum()))
    print(" mean n over time (every 10 periods, first 300):", ng[:300:10].mean(axis=1))
    print(" mean G over time:", Gg[:300:10].mean(axis=1))
