"""Isolated single-type groups (no dispersal, no conflict): equilibrium n, G, turnover, fluctuations, extinctions."""
import sys, time
import numpy as np
from world import simulate

configs = {  # name: (kind, sd, B, m0)
    "S_gauss1": ("gauss", 1.0, 2.5, 0.335),
    "S_gamma1(exp)": ("gamma", 1.0, 2.5, 0.295),
    "M_gauss2": ("gauss", 2.0, 2.5, 0.613),
    "M_gauss2.4": ("gauss", 2.4, 2.5, 0.75),
    "gauss0.5": ("gauss", 0.5, 2.5, 0.265),
    "B5_gauss2": ("gauss", 2.0, 5.0, 0.421),
}
names = sys.argv[1:] or list(configs)
for name in names:
    kind, sd, B, m0 = configs[name]
    for a in (0.25, 0.45):
        t0 = time.time()
        o = simulate(a=a, B=B, m0=m0, kind=kind, sd=sd, m=0.0, eps=0.0, conflict="none", T=2000, seed=1,
                     record_groups=True, start_n=32 if a == 0.25 else 26, start_G=0.5 if a == 0.25 else 0.28)
        n = o["n_g"][500:]; G = o["G_g"][500:]
        alive = n > 0
        S = n / 32 * G
        ever = (o["n_g"] == 0).any(axis=0).sum()
        first_ext = [int(np.argmax(o["n_g"][:, g] == 0)) for g in range(128) if (o["n_g"][:, g] == 0).any()]
        b = o["births"][500:].sum() / o["pop"][500:].sum()
        # lag-1..40 autocorrelation of group size (mean over surviving groups)
        surv = ~(o["n_g"] == 0).any(axis=0)
        ac = []
        if surv.sum() > 3:
            x = n[:, surv] - n[:, surv].mean(axis=0)
            for lag in (1, 5, 10, 20, 40):
                ac.append(float((x[:-lag] * x[lag:]).mean() / (x * x).mean()))
        print(f"{name:14s} a={a}: n mean={n[alive].mean():.1f} sd={n[alive].std():.1f} p1={np.percentile(n[alive],1):.0f} "
              f"G mean={G[alive].mean():.3f} sd={G[alive].std():.3f} S=nG/n0 mean={S[alive].mean():.3f} sd={S[alive].std():.3f} "
              f"b={b:.3f} groups extinct by 2000: {ever}/128 acf(1,5,10,20,40)={np.round(ac,2)} {time.time()-t0:.1f}s", flush=True)
