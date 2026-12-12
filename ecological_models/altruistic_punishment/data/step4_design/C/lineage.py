"""Single-lineage growth rate at a FIXED grass income (no feedback, one type, no punishment).

Energy walk: E <- E + F + I - M, F ~ noise with mean W0; die if E <= 0; split evenly at E >= B.
Returns per-period births/deaths per capita and growth rate lambda. Pure single-type computation.
"""
import sys
import numpy as np


def noise(rng, kind, W0, size):
    if kind == "poisson":
        return rng.poisson(W0, size).astype(float)
    if kind == "exp":
        return rng.exponential(W0, size)
    if kind.startswith("pkt"):  # packet of size S with prob W0/S
        S = float(kind[3:])
        return S * (rng.random(size) < W0 / S)
    if kind == "det":
        return np.full(size, W0)
    raise ValueError(kind)


def growth(I, B=2.5, M=1.25, W0=1.0, kind="poisson", npop=200_000, burn=150, T=300, seed=0, split="half"):
    rng = np.random.default_rng(seed)
    E = rng.uniform(B / 2, B, npop)
    logs, births, deaths, meanE = [], [], [], []
    for t in range(burn + T):
        E = E + noise(rng, kind, W0, E.size) + I - M
        alive = E > 0
        nd = E.size - alive.sum()
        E = E[alive]
        born = E >= B
        nb = born.sum()
        if split == "half":
            child = E[born] / 2
            E[born] = E[born] / 2
        else:  # parent pays B, child gets E0=float(split)
            E0 = float(split)
            child = np.full(nb, E0)
            E[born] = E[born] - B
        n_before = npop
        E = np.concatenate([E, child])
        if t >= burn:
            logs.append(np.log(E.size / n_before))
            births.append(nb / n_before)
            deaths.append(nd / n_before)
            meanE.append(E.mean())
        if E.size == 0:
            return dict(lam=-np.inf, b=0, d=1, meanE=0)
        E = rng.choice(E, npop, replace=True)
    return dict(lam=float(np.mean(logs)), b=float(np.mean(births)), d=float(np.mean(deaths)), meanE=float(np.mean(meanE)))


if __name__ == "__main__":
    kind = sys.argv[1] if len(sys.argv) > 1 else "poisson"
    B = float(sys.argv[2]) if len(sys.argv) > 2 else 2.5
    W0 = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
    M = W0 + 0.25
    print(f"noise={kind} B={B} W0={W0} M={M}")
    print(" I(grass income - pun)   lambda/period   births   deaths   meanE")
    for I in (-0.325, 0.0, 0.05, 0.10, 0.139, 0.20, 0.225, 0.25, 0.275, 0.30, 0.35, 0.45, 0.50, 0.65, 0.90):
        g = growth(I, B=B, M=M, W0=W0, kind=kind)
        print(f"  {I:7.3f}   {g['lam']:+.4f}   {g['b']:.4f}   {g['d']:.4f}   {g['meanE']:.3f}")
