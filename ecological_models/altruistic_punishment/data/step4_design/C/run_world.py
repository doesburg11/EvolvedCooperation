"""World-level checks (128 groups, dispersal 0.01, conflicts): single-type worlds and the type-neutral world."""
import sys, time
import numpy as np
from multiprocessing import Pool
from world import simulate, summary

SD, B, M0 = 1.0, 2.5, 0.325
B0 = 0.142
EPS = 0.015 * B0 / 0.31
T = 4400

def single(args):
    a, conflict, seed = args
    t0 = time.time()
    o = simulate(a=a, m0=M0, sd=SD, B=B, m=0.01, eps=EPS, conflict=conflict, T=T, seed=seed, burn=200, record_groups=True)
    s = summary(o)
    n = o["n_g"][T // 2:]
    s.update(a=a, conflict=conflict, seed=seed, secs=time.time() - t0, conflicts=o["conflicts"],
             n_sd=float(n[n > 0].std()), n_occ_mean=float(n[n > 0].mean()), min_occ=float(o["occ"].min()))
    return s

def neutral(args):
    start, seed = args
    t0 = time.time()
    o = simulate(a=0.25, m0=M0, sd=SD, B=B, m=0.01, eps=EPS, conflict="coin", T=T, seed=seed, burn=200,
                 neutral=True, neutral_start=start)
    f = o["freq"]  # columns: label0 (C), label1 (D), label2 (P)
    s = summary(o)
    s.update(start=start, seed=seed, secs=time.time() - t0, D_lr=float(f[T // 2:, 1].mean()), D_end=float(f[T - T // 10:, 1].mean()),
             P_lr=float(f[T // 2:, 2].mean()), C_lr=float(f[T // 2:, 0].mean()),
             D_q=[float(f[int(T * q) - 50:int(T * q), 1].mean()) for q in (0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0)],
             P_q=[float(f[int(T * q) - 50:int(T * q), 2].mean()) for q in (0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 1.0)])
    return s

if __name__ == "__main__":
    what = sys.argv[1]
    with Pool(24) as pool:
        if what == "single":
            tasks = [(a, c, s) for a in (0.25, 0.45) for c in ("coin", "S", "G") for s in range(4)]
            for r in pool.imap(single, tasks):
                print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
        if what == "neutral":
            tasks = [(st, 100 + s) for st in ("common", "foothold") for s in range(20)]
            res = pool.map(neutral, tasks)
            for st in ("common", "foothold"):
                rr = [r for r in res if r["start"] == st]
                D = np.array([r["D_lr"] for r in rr]); De = np.array([r["D_end"] for r in rr])
                print(st, "D long-run mean over seeds %.4f (sd %.4f, min %.3f, max %.3f); end %.4f (sd %.4f, min %.3f max %.3f)" % (
                    D.mean(), D.std(), D.min(), D.max(), De.mean(), De.std(), De.min(), De.max()))
                print("   P long-run %.4f C long-run %.4f" % (np.mean([r["P_lr"] for r in rr]), np.mean([r["C_lr"] for r in rr])))
                print("   D at 5,10,20,30,50,75,100%% of run:", np.round(np.mean([r["D_q"] for r in rr], axis=0), 3))
                print("   P at 5,10,20,30,50,75,100%% of run:", np.round(np.mean([r["P_q"] for r in rr], axis=0), 3))
                print("   mean n %.2f b %.4f G %.3f occ %.2f ext/run %.1f recol/run %.1f secs %.1f" % (
                    np.mean([r["mean_n"] for r in rr]), np.mean([r["b"] for r in rr]), np.mean([r["G"] for r in rr]),
                    np.mean([r["occ"] for r in rr]), np.mean([r["ext"] for r in rr]), np.mean([r["recol"] for r in rr]),
                    np.mean([r["secs"] for r in rr])))
