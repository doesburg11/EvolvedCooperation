"""Single-lineage growth rate as a function of constant net drift c = (grass income - net cost), one type,
no punishment, no feedback. Shock laws: gauss(sd), gamma(mean1,var v) minus 1 (centred), exp (centred).
lambda depends only on c. Find c0 with lambda(c0)=0, turnover b0 there, slope dlambda/dc there.
"""
import sys
import numpy as np
from scipy.optimize import brentq


def shock(rng, kind, s, size):
    if kind == "gauss":
        return s * rng.standard_normal(size)
    if kind == "gamma":  # mean 1, variance s^2, centred
        v = s * s
        return rng.gamma(1.0 / v, v, size) - 1.0
    if kind == "poisson":  # items of size s^2 at rate 1/s^2: mean 1, var s^2, centred
        v = s * s
        return v * rng.poisson(1.0 / v, size) - 1.0
    raise ValueError(kind)


def growth(c, B, kind, s, npop=300_000, burn=60, T=120, seed=0):
    rng = np.random.default_rng(seed)
    E = rng.uniform(B / 2, B, npop)
    logs, births, meanE = [], [], []
    for t in range(burn + T):
        E = E + shock(rng, kind, s, E.size) + c
        E = E[E > 0]
        born = E >= B
        nb = born.sum()
        E[born] *= 0.5
        E = np.concatenate([E, E[born]])
        if E.size == 0:
            return -9.0, 0.0, 0.0
        if t >= burn:
            logs.append(np.log(E.size / npop)); births.append(nb / npop); meanE.append(E.mean())
        E = rng.choice(E, npop, replace=True)
    return float(np.mean(logs)), float(np.mean(births)), float(np.mean(meanE))


def analyse(B, kind, s):
    f = lambda c: growth(c, B, kind, s)[0]
    c0 = brentq(f, -6.0, 1.0, xtol=2e-3)
    lam0, b0, mE = growth(c0, B, kind, s, seed=1)
    lp = growth(c0 + 0.1, B, kind, s, seed=2)[0]
    lm = growth(c0 - 0.1, B, kind, s, seed=3)[0]
    slope = (lp - lm) / 0.2
    lD = growth(c0 + 0.2, B, kind, s, seed=4)[0]       # +0.2: lone over-grazer's gain at G=0.5
    lpun = growth(c0 + 0.2 - 0.775, B, kind, s, seed=5)[0]  # income shifted by -0.575 (closed-form shift only)
    return dict(B=B, kind=kind, s=s, c0=c0, net_cost_m0=0.25 - c0, b0=b0, meanE=mE, slope=slope,
                lam_plus02=lD, s_per_gen=lD / b0, lam_minus0575=lpun)


if __name__ == "__main__":
    kind = sys.argv[1]
    B = float(sys.argv[2])
    for s in [float(x) for x in sys.argv[3:]]:
        r = analyse(B, kind, s)
        print(f"{kind} B={B} sd={s:.2f}: c0={r['c0']:+.3f} m0={r['net_cost_m0']:.3f} b0={r['b0']:.3f} meanE={r['meanE']:.2f} "
              f"slope={r['slope']:.3f} lam(+0.2)={r['lam_plus02']:+.4f} s/gen={r['s_per_gen']:.2f} lam(-0.575)={r['lam_minus0575']:+.3f}", flush=True)
