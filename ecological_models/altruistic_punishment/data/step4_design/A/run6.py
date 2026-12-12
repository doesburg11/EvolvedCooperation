import sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary
M = 1.2687
EPS = 0.00351
T = 8600

def job(args):
    kind, K, a, start, seed = args
    t0 = time.time()
    if kind == "meta":   # single-type metapopulation: dispersal + grass-decided conflicts, no mutation
        o = simulate(N=128, K=K, a=(a,) * 3, W0=1.0, M=M, Bp=2.5, m=0.01, eps=EPS, mu_b=0.0, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", conflict="grass_single", record_groups=True)
    else:                  # neutral
        o = simulate(N=128, K=K, a=(a,) * 3, W0=1.0, M=M, Bp=2.5, m=0.01, eps=EPS, mu_b=0.02, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", start=start, conflict="coin", record_groups=True)
    s = summary(o, 128)
    f = o["freq"]
    half, tenth = T // 2, T - T // 10
    ng = o["n_g"].astype(float); Gg = o["G_g"].astype(float)
    Gind = float((ng[half:] * Gg[half:]).sum() / ng[half:].sum())
    res = dict(kind=kind, K=K, a=a, start=start, seed=seed, n=round(float(s["n_mean"]), 2), G=round(float(s["G_mean"]), 4),
               G_ind=round(Gind, 4), b=round(float(s["b"]), 4), sd_n=round(float(s["n_sd_between"]), 2),
               sd_G=round(float(Gg[half:].std(axis=1).mean()), 3),
               nmin=int(s["nmin"]), nmax=int(s["nmax"]), empty=round(float(s["empty_frac"]), 5), ext=int(o["ext_events"]),
               ration=o["ration"], D_long=round(float(f[half:, 2].mean()), 4), D_end=round(float(f[tenth:, 2].mean()), 4),
               P_long=round(float(f[half:, 1].mean()), 4), conflicts=o["conflicts"], pop_min=int(o["pop"].min()),
               frac_n_lt8=round(float((ng[half:] < 8).mean()), 5), deficit=round(float(s["deficit"]), 3),
               secs=round(time.time() - t0, 1))
    return res

if __name__ == "__main__":
    jobs = []
    which = sys.argv[1]
    if which == "neutral":
        for s in range(8):
            jobs.append(("neutral", 32, 0.25, "common", 1100 + s))
            jobs.append(("neutral", 32, 0.25, "foothold", 1200 + s))
    elif which == "meta":
        for s in range(3):
            jobs.append(("meta", 32, 0.25, "mono", 1300 + s))
            jobs.append(("meta", 32, 0.45, "mono", 1400 + s))
        for s in range(2):
            jobs.append(("meta", 8, 0.25, "mono", 1500 + s))
            jobs.append(("meta", 8, 0.45, "mono", 1600 + s))
            jobs.append(("meta", 16, 0.25, "mono", 1900 + s))
            jobs.append(("meta", 16, 0.45, "mono", 2000 + s))
            jobs.append(("meta", 64, 0.25, "mono", 1700 + s))
            jobs.append(("meta", 64, 0.45, "mono", 1800 + s))
    t0 = time.time()
    with Pool(24) as p:
        for r in p.imap(job, jobs):
            print(r, flush=True)
    print("secs", round(time.time() - t0, 1))
