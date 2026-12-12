"""Single-type checks at sd=1 gauss, B=2.5: (1) m0 scan for mean n; (2) n0 = 8,16,64; (3) sd 0.75,1.25,1.5;
(4) transients from perturbed starts (single-type groups only)."""
import sys, time
import numpy as np
from world import simulate

def stats(o, n0, T0=500):
    n = o["n_g"][T0:]; G = o["G_g"][T0:]
    alive = n > 0
    ever = (o["n_g"] == 0).any(axis=0).sum()
    b = o["births"][T0:].sum() / max(o["pop"][T0:].sum(), 1)
    S = n / n0 * G
    return (f"n={n[alive].mean():.1f}±{n[alive].std():.1f} (CV {n[alive].std()/n[alive].mean():.2f}) G={G[alive].mean():.3f}±{G[alive].std():.3f} "
            f"S={S[alive].mean():.3f}±{S[alive].std():.3f} b={b:.3f} extinct {ever}/128")

what = sys.argv[1]
if what == "m0":
    for m0 in (0.30, 0.315, 0.325, 0.335):
        o = simulate(a=0.25, m0=m0, sd=1.0, m=0.0, eps=0.0, T=3000, seed=3, record_groups=True)
        print("m0", m0, "C:", stats(o, 32), flush=True)
if what == "n0":
    for n0 in (8, 16, 64):
        for a, sn, sG in ((0.25, n0, 0.5), (0.45, int(0.8 * n0), 0.28)):
            o = simulate(a=a, n0=n0, m0=0.335, sd=1.0, m=0.0, eps=0.0, T=2000, seed=4, record_groups=True, start_n=sn, start_G=sG)
            print("n0", n0, "a", a, stats(o, n0), flush=True)
if what == "sd":
    for sd, m0 in ((0.75, 0.293), (1.25, 0.391), (1.5, 0.458)):
        for a, sn, sG in ((0.25, 32, 0.5), (0.45, 26, 0.28)):
            o = simulate(a=a, m0=m0, sd=sd, m=0.0, eps=0.0, T=2000, seed=5, record_groups=True, start_n=sn, start_G=sG)
            print("sd", sd, "a", a, stats(o, 32), flush=True)
if what == "trans":
    # (i) over-grazers placed at the restrainer state (n=32, G=0.5); (ii) restrainers placed on a degraded patch (G=0.2..0.3)
    for label, a, sn, sG in (("D from (32,0.5)", 0.45, 32, 0.5), ("C from (32,0.28)", 0.25, 32, 0.28), ("C from (32,0.15)", 0.25, 32, 0.15),
                             ("C from (3,1.0)", 0.25, 3, 1.0), ("D from (3,1.0)", 0.45, 3, 1.0), ("C from (1,1.0)", 0.25, 1, 1.0), ("D from (1,1.0)", 0.45, 1, 1.0)):
        o = simulate(a=a, N=128 * 8, m0=0.335, sd=1.0, m=0.0, eps=0.0, T=300, seed=6, record_groups=True, start_n=sn, start_G=sG)
        n = o["n_g"]
        ext = [(n[:t + 1] == 0).any(axis=0).mean() for t in (10, 25, 50, 100, 299)]
        traj = [round(float(n[t].mean()), 1) for t in (0, 5, 10, 15, 20, 30, 40, 60, 100, 200)]
        gtraj = [round(float(o["G_g"][t].mean()), 2) for t in (0, 5, 10, 15, 20, 30, 40, 60, 100, 200)]
        print(label, "mean n at t=0,5,10,15,20,30,40,60,100,200:", traj, "G:", gtraj, "frac extinct by 10,25,50,100,300:", np.round(ext, 3), flush=True)
