import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=200, precision=4, suppress=True)
# 1. conflict odds under the size rule and under step 3's grass rule, from the stationary single-type populations
c = np.load('pop_allC.npz'); d = np.load('pop_allD.npz')
rng = np.random.default_rng(0)
nc = c['ng'].ravel().astype(float); gc = c['Gg'].ravel()
nd = d['ng'].ravel().astype(float); gd = d['Gg'].ravel()
k = 400000
i = rng.integers(0, nc.size, k); j = rng.integers(0, nd.size, k)
a, b = nc[i], nd[j]
ok = (a + b) > 0
p_size = (a[ok] / (a[ok] + b[ok]))
occ = b[ok] > 0
print(f"restrainer patch vs over-grazer patch, size rule: P(restrainers win) = {p_size.mean():.3f} overall; {p_size[occ].mean():.3f} when the over-grazer patch is occupied; over-grazer patch empty in {1-occ.mean():.3f} of pairings")
pg = 0.5 * (1 + gc[i] - gd[j])
print(f"same pairs, step-3 grass rule (occupied pairs only): P(restrainers win) = {pg[ok][occ].mean():.3f}; mean grass restrainer patches {gc.mean():.3f}, over-grazer patches occupied {gd[nd>0].mean():.3f}, all {gd.mean():.3f}")
print(f"deterministic fixed-point sizes 32 vs 25.68: size rule {32/(32+25.68):.3f}; grass rule {0.5*(1+0.5-0.2778):.3f}")
print(f"size distribution restrainer patches: mean {nc.mean():.2f}, sd {nc.std():.2f}, 1%/50%/99%: {np.percentile(nc,[1,50,99])}")
print(f"size distribution over-grazer patches (occupied): mean {nd[nd>0].mean():.2f}, sd {nd[nd>0].std():.2f}, 1%/50%/99%: {np.percentile(nd[nd>0],[1,50,99])}")
# two restrainer patches: how noisy is the size rule between like groups
i2 = rng.integers(0, nc.size, k)
pp = nc[i] / (nc[i] + nc[i2])
print(f"restrainer vs restrainer: sd of the win probability {pp.std():.3f}")

# 2. initial transient under different starting energies (restrainer population, isolated patches, 128 patches, 300 periods)
print("\ninitial transient of an all-restrainer population (128 isolated patches of 32, grass 0.5), total population:")
def run_init(kind):
    # monkey: pass init via init_E hook: implement by post-editing energies is not possible -> small local copy of the loop
    import s4
    rng0 = np.random.default_rng(42)
    return None
