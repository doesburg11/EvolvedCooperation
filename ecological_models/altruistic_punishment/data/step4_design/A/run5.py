import sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary
M = 1.2687
T = 9000

def job(args):
    kind, K, a, start, seed = args
    t0 = time.time()
    if kind == "iso":
        o = simulate(N=128, K=K, a=(a,) * 3, W0=1.0, M=M, Bp=2.5, m=0.0, eps=0.0, mu_b=0.0, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", record_groups=True)
    elif kind == "meta":   # single-type metapopulation: dispersal + grass-decided conflicts, no mutation
        o = simulate(N=128, K=K, a=(a,) * 3, W0=1.0, M=M, Bp=2.5, m=0.01, eps=0.015, mu_b=0.0, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", conflict="grass_single", record_groups=True)
    else:                  # neutral
        o = simulate(N=128, K=K, a=(a,) * 3, W0=1.0, M=M, Bp=2.5, m=0.01, eps=0.015, mu_b=0.02, T=T, seed=seed,
                     G0=0.5, e0_mode="tent", start=start, conflict="coin", record_groups=True)
    s = summary(o, 128)
    f = o["freq"]
    half, tenth = T // 2, T - T // 10
    ng = o["n_g"]
    res = dict(kind=kind, K=K, a=a, start=start, seed=seed, n=round(s["n_mean"], 2), G=round(s["G_mean"], 4),
               b=round(s["b"], 4), sd_n=round(s["n_sd_between"], 2), nmin=int(s["nmin"]), nmax=int(s["nmax"]),
               empty=round(s["empty_frac"], 5), ext=int(o["ext_events"]), ration=o["ration"],
               D_long=round(float(f[half:, 2].mean()), 4), D_end=round(float(f[tenth:, 2].mean()), 4),
               P_long=round(float(f[half:, 1].mean()), 4), conflicts=o["conflicts"],
               pop_min=int(o["pop"].min()), frac_n_lt8=round(float((ng[half:] < 8).mean()), 5),
               D_at=[round(float(f[t - 50:t, 2].mean()), 3) for t in (500, 1000, 2000, 3000, 4500)],
               secs=round(time.time() - t0, 1))
    return res

if __name__ == "__main__":
    jobs = []
    for s in range(6):
        jobs.append(("neutral", 32, 0.25, "common", 100 + s))
        jobs.append(("neutral", 32, 0.25, "foothold", 200 + s))
    for s in range(2):
        jobs.append(("iso", 32, 0.25, "mono", 300 + s))
        jobs.append(("iso", 32, 0.45, "mono", 400 + s))
        jobs.append(("meta", 32, 0.25, "mono", 500 + s))
        jobs.append(("meta", 32, 0.45, "mono", 600 + s))
    t0 = time.time()
    with Pool(20) as p:
        for r in p.imap(job, jobs):
            print(r, flush=True)
    print("secs", round(time.time() - t0, 1))
