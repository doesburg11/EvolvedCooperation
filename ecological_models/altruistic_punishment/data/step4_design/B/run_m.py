import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
c = np.load('pop15_allC.npz'); d = np.load('pop15_allD.npz')
rng = np.random.default_rng(0)
nc = c['ng'].ravel().astype(float); gc = c['Gg'].ravel(); nd = d['ng'].ravel().astype(float); gd = d['Gg'].ravel()
k = 400000
i = rng.integers(0, nc.size, k); j = rng.integers(0, nd.size, k)
a, b = nc[i], nd[j]; ok = (a + b) > 0; occ = b[ok] > 0
ps = a[ok] / (a[ok] + b[ok])
pg = 0.5 * (1 + gc[i] - gd[j])
print(f"eps=0.015: restrainer patch vs over-grazer patch, size rule: {ps.mean():.3f} overall, {ps[occ].mean():.3f} when occupied; over-grazer patch empty in {1-occ.mean():.3f}; step-3 grass rule (occupied pairs) {pg[ok][occ].mean():.3f}")
print(f"  restrainer patches: size mean {nc.mean():.2f} sd {nc.std():.2f} (1%/50%/99% {np.percentile(nc,[1,50,99])}), grass mean {gc.mean():.3f}; over-grazer occupied: size {nd[nd>0].mean():.2f} sd {nd[nd>0].std():.2f}, grass occupied {gd[nd>0].mean():.3f}, all patches {gd.mean():.3f}")
i2 = rng.integers(0, nc.size, k); pp = nc[i] / np.maximum(nc[i] + nc[i2], 1)
print(f"  restrainer vs restrainer: sd of win probability {pp.std():.3f}")
# U4 settings: per-birth rates scaled up (m = 0.058), T = 2000, eps 0.015: single-type persistence
for kind in ("allC", "allD"):
    for seed in (950000, 950001, 950002):
        o = simulate(N=128, start=kind, m=0.058, eps=0.015, T=2000, seed=seed, init_E="u0B")
        h = slice(1000, 2000)
        print(f"U4-like ({kind}, m=0.058, T=2000) seed {seed}: extinct {o.get('extinct_at')}, mean n {o['n'][h].mean():.0f}, occupancy {o['occ'][h].mean():.3f} (min {o['occ'][200:].min():.3f}), b {o['births'][h].sum()/o['n'][h].sum():.4f}, group extinctions {o['ext_events']}")
# neutral reference at U4 settings (mu_b = 0.116, m = 0.058, T = 2000)
fd = []
for seed in range(950100, 950108):
    o = simulate(N=128, start="neutral3", aD=0.25, m=0.058, mu_b=0.116, eps=0.015, T=2000, seed=seed, init_E="u0B")
    fd.append((o['fD'][1000:].mean(), o['fD'][1800:].mean()))
fd = np.array(fd); print(f"neutral at U4 settings (8 seeds): D second half {fd[:,0].mean():.4f} (sd {fd[:,0].std(ddof=1):.4f}); last tenth {fd[:,1].mean():.4f} (sd {fd[:,1].std(ddof=1):.4f})")
# neutral at the primary settings but T = 2000 (why the run must be longer than step 3's 2000 periods)
fd = []
for seed in range(950200, 950208):
    o = simulate(N=128, start="neutral3", aD=0.25, m=0.01, mu_b=0.02, eps=0.015, T=2000, seed=seed, init_E="u0B")
    fd.append((o['fD'][1000:].mean(), o['fD'][1800:].mean()))
fd = np.array(fd); print(f"neutral at primary settings but T = 2000 (8 seeds, all-P start): D second half {fd[:,0].mean():.4f}; last tenth {fd[:,1].mean():.4f}  -> not relaxed to 1/3")
