"""Dry run of the proposed Stage 0 with the scratch simulator (type-neutral world R, R' and single-type
over-grazer world O; no punishment anywhere). Also the mean-field map check."""
import sys, time
import numpy as np
from multiprocessing import Pool
from world import simulate, summary

SD, B, M0 = 1.0, 2.5, 0.325
T0, EPS0 = 4400, 0.0069

def runR(args):
    start, seed = args
    o = simulate(a=0.25, m0=M0, sd=SD, B=B, m=0.01, eps=EPS0, conflict="coin", T=T0, seed=seed, burn=200,
                 neutral=True, neutral_start=start, record_groups=True)
    n = o["n_g"][T0 // 2:]; G = o["G_g"][T0 // 2:]
    occ = n > 0
    f = o["freq"][:, 1]
    ma = np.convolve(f, np.ones(200) / 200, mode="valid")
    s = summary(o)
    s.update(kind="R", start=start, seed=seed, S=float((n / 32 * G)[occ].mean()), n_occ=float(n[occ].mean()), G_occ=float(G[occ].mean()),
             n_max=int(o["n_g"].max()), ma=ma[::50].astype(np.float32))
    return s

def runO(seed):
    N = 128
    o = simulate(a=0.45, m0=M0, sd=SD, B=B, m=0.01, eps=EPS0, conflict="coin", T=T0, seed=seed, burn=200,
                 record_groups=True, start_n=25, start_G=0.29)
    n = o["n_g"][T0 // 2:]; G = o["G_g"][T0 // 2:]
    occ = n > 0
    s = summary(o)
    s.update(kind="O", seed=seed, S=float((n / 32 * G)[occ].mean()), n_occ=float(n[occ].mean()), G_occ=float(G[occ].mean()),
             n_max=int(o["n_g"].max()))
    return s

if __name__ == "__main__":
    t0 = time.time()
    with Pool(15) as pool:
        r1 = pool.map_async(runR, [(st, 90000 + s) for st in ("common", "foothold") for s in range(5)])
        r2 = pool.map_async(runO, [91000 + s for s in range(5)])
        R, O = r1.get(), r2.get()
    Rc = [r for r in R if r["start"] == "common"]; Rf = [r for r in R if r["start"] == "foothold"]
    b0 = np.mean([r["b"] for r in Rc])
    nR, GR, SR = (np.mean([r[k] for r in Rc]) for k in ("n_occ", "G_occ", "S"))
    nO, GO, SO = (np.mean([r[k] for r in O]) for k in ("n_occ", "G_occ", "S"))
    print(f"R: b0={b0:.4f} n={nR:.2f} G={GR:.3f} S={SR:.3f} occ={np.mean([r['occ'] for r in Rc]):.2f} ext/run={np.mean([r['ext'] for r in Rc]):.1f} max n={max(r['n_max'] for r in Rc)}")
    print(f"O: b={np.mean([r['b'] for r in O]):.4f} n={nO:.2f} G={GO:.3f} S={SO:.3f} occ={np.mean([r['occ'] for r in O]):.2f} ext/run={np.mean([r['ext'] for r in O]):.1f} max n={max(r['n_max'] for r in O)}")
    eps_gen = 0.015 / 0.31
    w = 0.5 * (1 + SR - SO)
    tau = 1 / (eps_gen * (2 * w - 1))
    Tgen = max(620, 12 * tau)
    T = 100 * int(np.ceil(Tgen / b0 / 100))
    print(f"eps = {0.015 * b0 / 0.31:.5f}; w = {w:.3f}; tau_g = {tau:.1f} generations; T_gen = {Tgen:.0f}; T = {T} periods; generation = {1 / b0:.2f} periods")
    for name, rr in (("common", Rc), ("foothold", Rf)):
        ma = np.mean([r["ma"] for r in rr], axis=0)  # 5-seed mean of the 200-period moving average of D, every 50 periods
        inside = (ma >= 0.30) & (ma <= 0.37)
        last_out = np.max(np.nonzero(~inside)[0]) if (~inside).any() else -1
        print(f"t_bal ({name}): 5-seed mean of D stays in 0.30-0.37 from period {(last_out + 1) * 50 + 200}  (min after: {ma[last_out + 1:].min():.3f}, max {ma[last_out + 1:].max():.3f})")
    print(f"{time.time() - t0:.0f} s")
    # mean-field map: G' = G + rG(1-G) - (n/n0) a G ; n' = n * exp(slope * (2 a G - I0))
    for a in (0.25, 0.45):
        I0, slope, r, n0 = 0.24, 0.58, 0.5, 32
        G, n = 0.6, 20.0
        for t in range(3000):
            G, n = min(max(G + r * G * (1 - G) - n / n0 * a * G, 0), 1), n * np.exp(slope * (2 * a * G - I0))
        Gs = I0 / (2 * a); ns = n0 * r * (1 - Gs) / a
        J = np.array([[1 - r * Gs, -a * Gs / n0], [ns * slope * 2 * a, 1.0]])
        ev = np.linalg.eigvals(J)
        print(f"mean field a={a}: iterated to G={G:.4f} n={n:.2f}; closed form G*={Gs:.4f} n*={ns:.2f} S*={ns / n0 * Gs:.3f}; eigenvalues {np.round(ev, 3)} |ev|={abs(ev[0]):.3f} "
              f"period={2 * np.pi / abs(np.angle(ev[0])) if abs(np.angle(ev[0])) > 1e-9 else float('inf'):.1f} decay time={-1 / np.log(abs(ev[0])):.1f}")
