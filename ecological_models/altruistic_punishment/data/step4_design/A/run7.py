import sys
import numpy as np
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary
M = 1.2687; W0 = 1.0; B = 2.5; r = 0.5; K = 32
d, deficit = 0.072, 0.428
Meff = M - d * deficit
print("M_eff", round(Meff, 4), "net", round(Meff - W0, 4))
for name, a in (("restrainer", 0.25), ("over-grazer", 0.45)):
    Gs = (Meff - W0) / (2 * a); ns = K * (r / a) * (1 - Gs)
    J = np.array([[1 - r * Gs, -a * Gs / K], [2 * a * ns / B, 1.0]])
    ev = np.linalg.eigvals(J)
    print(name, "G*", round(Gs, 4), "n*", round(ns, 2), "eig", np.round(ev, 4), "modulus", np.round(np.abs(ev), 4),
          "period", round(2 * np.pi / abs(np.angle(ev[0])), 1) if abs(ev[0].imag) > 0 else None,
          "stable for B >", round(2 * a * (1 - Gs), 3))
    # iterate the deterministic map from the registered start (G=0.5, n=32)
    G, n = 0.5, 32.0
    traj = []
    for t in range(400):
        G_new = min(1.0, G + r * G * (1 - G) - min(1.0, a * n / K) * G)
        n = n * (1 + (W0 + 2 * a * G - Meff) / B)
        G = G_new
        traj.append((G, n))
    tr = np.array(traj)
    print("   map: min n", round(tr[:, 1].min(), 2), "max n", round(tr[:, 1].max(), 2), "at t=400", np.round(tr[-1], 4),
          "n at t=10,20,40,80:", np.round(tr[[9, 19, 39, 79], 1], 2))
    # stochastic isolated groups: spectrum of group size
    o = simulate(N=256, K=K, a=(a,) * 3, W0=W0, M=M, Bp=B, m=0.0, eps=0.0, T=4096 + 500, seed=77, G0=0.5,
                 e0_mode="tent", record_groups=True)
    ng = o["n_g"][500:].astype(float)
    ok = (ng > 0).all(0)
    x = ng[:, ok] - ng[:, ok].mean(0)
    ps = (np.abs(np.fft.rfft(x, axis=0)) ** 2).mean(1)
    f = np.fft.rfftfreq(x.shape[0])
    kpk = np.argmax(ps[5:]) + 5
    ac = [float(np.mean(x[:-L] * x[L:]) / np.mean(x * x)) for L in (1, 5, 10, 17, 25, 34, 50)]
    print("   stochastic: mean n", round(ng[:, ok].mean(), 2), "sd over time within group", round(x.std(), 2),
          "spectral peak period", round(1 / f[kpk], 1), "autocorr lags 1,5,10,17,25,34,50:", np.round(ac, 2))
# life history in the neutral world: lifetime and reproduction per newborn, via energy random walk at the stationary income
rng = np.random.default_rng(5)
mu_inc = Meff   # mean income equals effective metabolic cost at equilibrium
nb = 400000
E = np.full(nb, B); alive = np.ones(nb, bool); age = np.zeros(nb); kids = np.zeros(nb)
for t in range(600):
    xi = rng.exponential(1.0, nb)
    E = E + mu_inc * xi - M
    age += alive
    dead = alive & (E <= 0); alive &= ~dead
    born = alive & (E >= 2 * B); E[born] -= B; kids[born] += 1
print("newborn cohort at stationary income: mean lifetime", round(age.mean(), 2), "median", np.median(age),
      "share never reproducing", round((kids == 0).mean(), 3), "mean offspring", round(kids.mean(), 3),
      "share dead within 3 periods", round((age <= 3).mean(), 3), "alive after 600", alive.mean())
