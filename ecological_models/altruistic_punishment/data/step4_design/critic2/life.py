import numpy as np, iso
# D-group lifetime from equilibrium start (26, 0.278) vs (32, 0.5), design B, whole-run extinction times
for n0, G0 in ((26, 0.278), (32, 0.5)):
    r = iso.run('B', 0.45, N=512, T=2000, n_init=n0, G_init=G0, seed=9)
    print('start', n0, G0, 'ext', r['ext'], 'median life', r['med_life'])
