import numpy as np, iso, json
# (a) S statistics in design-B ecology, isolated single-type groups; D groups pooled while alive over whole run
for a, n0, G0, T in ((0.25, 32, 0.5, 3000), (0.45, 26, 0.278, 1200)):
    r = iso.run('B', a, N=256, T=T, n_init=n0, G_init=G0, rec=True, seed=5)
    ns, Gs = r['ns'], r['Gs']; occ = ns > 0
    S = ns*Gs/32
    print('B', a, 'ext', r['ext'], 'med_life', r['med_life'], 'n', ns[occ].mean(), 'G', Gs[occ].mean(), 'S', S[occ].mean(), 'S sd', S[occ].std(),
          'cov(n,G)', np.cov(ns[occ], Gs[occ])[0,1], 'occupancy in window', occ.mean())
