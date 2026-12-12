"""Single-type group life histories (isolated patches, no dispersal, no conflict):
 (i) founding from ONE founder on an ungrazed patch (G=1): establishment probability, time to 25 members;
 (ii) over-grazer group lifetime from founding and from a full group on reference grass (n=32, G=0.5);
 (iii) sensitivity of the over-grazer lifetime to the grass floor."""
import numpy as np, sys
sys.path.insert(0, '.')
from s4 import simulate
np.set_printoptions(linewidth=200, precision=3, suppress=True)

def lifetimes(o):
    ng = o['ng']; T, N = ng.shape
    alive = ng > 0
    last = np.where(alive.any(axis=0), T - 1 - np.argmax(alive[::-1], axis=0), -1)
    return last

N = 512
for start in ("allC", "allD"):
    for n_init, G0, lab in ((1, 1.0, "one founder, ungrazed patch"), (32, 0.5, "32 members, grass 0.5")):
        T = 4000
        o = simulate(N=N, start=start, m=0.0, eps=0.0, T=T, G0=G0, n_init=n_init, seed=5, record_groups=True, init_E=1.25 if n_init == 1 else "uniform")
        ng = o['ng']
        last = lifetimes(o)
        surv = (ng[-1] > 0).mean()
        early = (last < 30).mean()
        reach = np.array([np.argmax(ng[:, g] >= 25) if (ng[:, g] >= 25).any() else -1 for g in range(N)])
        est = (reach >= 0).mean()
        dead = last[last < T - 1]
        occ_n = np.where(ng > 0, ng, np.nan)
        print(f"{start}, {lab}: reached 25 members {est:.3f} (median time {np.median(reach[reach>=0]) if est>0 else float('nan'):.0f} periods); "
              f"died within 30 periods {early:.3f}; alive at {T}: {surv:.3f}; "
              f"lifetime of those that died: median {np.median(dead) if dead.size else float('nan'):.0f}, mean {dead.mean() if dead.size else float('nan'):.0f}, quartiles {np.percentile(dead,[25,75]) if dead.size else None}; "
              f"mean size while alive {np.nanmean(occ_n):.1f}; max size {ng.max()}; floor hits {o['floor']}; demand>1: {o['demand_gt1']}")
        if start == "allD" and n_init == 32:
            # exponential fit of the lifetime after the first 100 periods -> per-period extinction hazard
            lt = last.astype(float); lt[last == T - 1] = np.inf
            at_risk = (lt >= 100).sum(); died_after = ((lt >= 100) & np.isfinite(lt)).sum()
            expo = np.where(np.isfinite(lt), lt, T)[lt >= 100] - 100
            print(f"   hazard after period 100: {died_after / expo.sum():.5f} per period (mean residual lifetime {expo.sum()/max(died_after,1):.0f} periods)")
print("\nsensitivity of the over-grazer group to the grass floor (32 members, grass 0.5; N=512, T=4000):")
for Gmin in (1/256, 1/128, 1/64, 1/32, 1/16):
    o = simulate(N=N, start="allD", m=0.0, eps=0.0, T=4000, G0=0.5, n_init=32, seed=6, record_groups=True, Gmin=Gmin)
    last = lifetimes(o); surv = (o['ng'][-1] > 0).mean(); dead = last[last < 3999]
    print(f"  floor {Gmin:.4f}: alive at 4000: {surv:.3f}; median lifetime of the dead {np.median(dead) if dead.size else float('nan'):.0f}; floor hits per group-period alive {o['floor']/max((o['ng']>0).sum(),1):.4f}")
print("\nrestrainer group, same floors (extinctions in 512 groups x 4000 periods):")
for Gmin in (1/256, 1/64, 1/16):
    o = simulate(N=N, start="allC", m=0.0, eps=0.0, T=4000, G0=0.5, n_init=32, seed=7, record_groups=True, Gmin=Gmin)
    print(f"  floor {Gmin:.4f}: extinct groups {(o['ng'][-1]==0).sum()}, min size after period 500: {o['ng'][500:].min()}, floor hits {o['floor']}")
