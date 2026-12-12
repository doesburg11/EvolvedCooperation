"""Scratch simulator for step-4 design checks. ONLY single-type worlds (one grazing rate, no punishment,
no mutation of grazing behaviour) and type-neutral worlds (labels with identical behaviour).
Never simulates restrainers together with over-grazers, never simulates punishment.
"""
from __future__ import annotations
import numpy as np


def shock(rng, kind, s, size):
    if kind == "gauss":
        return s * rng.standard_normal(size)
    if kind == "gamma":
        v = s * s
        return rng.gamma(1.0 / v, v, size) - 1.0
    if kind == "poisson":
        v = s * s
        return v * rng.poisson(1.0 / v, size) - 1.0
    raise ValueError(kind)


def simulate(a=0.25, N=128, n0=32, r=0.5, B=2.5, m0=0.335, kind="gauss", sd=1.0, m=0.01, eps=0.015,
             conflict="none", T=2000, seed=0, start_n=None, start_G=None, neutral=False, mu_b=0.02,
             neutral_start="common", burn=0, record_groups=False, a_by_group=None):
    """a_by_group: optional array of per-group grazing rates for worlds where each GROUP is single-type and
    there is no dispersal/conflict/mutation (independent single-type groups side by side)."""
    rng = np.random.default_rng(seed)
    start_n = n0 if start_n is None else start_n
    grp = np.repeat(np.arange(N), start_n)
    E = rng.uniform(B / 2, B, grp.size)
    G = np.full(N, 0.5 if start_G is None else start_G)
    lab = None
    if neutral:
        lab = np.full(grp.size, 2, dtype=np.int8)  # all "P"
        if neutral_start == "foothold":
            lab[:] = 1
            lab[grp == 0] = 2
    out = dict(pop=np.zeros(T), meanG=np.zeros(T), births=np.zeros(T), deaths=np.zeros(T), occ=np.zeros(T),
               ext=0, recol=0, conflicts=0)
    if neutral:
        out["freq"] = np.zeros((T, 3))
    if record_groups:
        out["n_g"] = np.zeros((T, N), dtype=np.int32)
        out["G_g"] = np.zeros((T, N), dtype=np.float32)
    was_occ = np.ones(N, bool)
    for t in range(-burn, T):
        live = t >= 0  # during burn-in: no dispersal, no conflict, no mutation
        n_g = np.bincount(grp, minlength=N)
        rate = np.full(grp.size, a) if a_by_group is None else a_by_group[grp]
        d_g = np.bincount(grp, weights=rate, minlength=N) / n0
        rho = np.where(d_g > 1.0, 1.0 / np.maximum(d_g, 1e-12), 1.0)
        inc = 2.0 * rate * (rho * G)[grp]
        E = E + inc - m0 + shock(rng, kind, sd, E.size)
        G = np.clip(G + r * G * (1.0 - G) - rho * d_g * G, 0.0, 1.0)
        alive = E > 0
        nd = E.size - int(alive.sum())
        grp, E = grp[alive], E[alive]
        if neutral:
            lab = lab[alive]
        born = E >= B
        nb = int(born.sum())
        E[born] *= 0.5
        cg = grp[born].copy()
        cE = E[born].copy()
        if live and m > 0 and nb:
            disp = rng.random(nb) < m
            other = rng.integers(0, N - 1, nb)
            other = other + (other >= cg)
            cg = np.where(disp, other, cg)
        if neutral:
            cl = lab[born].copy()
            if live:
                mut = rng.random(nb) < mu_b
                shift = rng.integers(1, 3, nb).astype(np.int8)
                cl = np.where(mut, (cl + shift) % 3, cl).astype(np.int8)
            lab = np.concatenate([lab, cl])
        grp = np.concatenate([grp, cg])
        E = np.concatenate([E, cE])
        if live and conflict != "none" and eps > 0:
            n_g = np.bincount(grp, minlength=N)
            perm = rng.permutation(N)
            A, Bq = perm[0::2], perm[1::2]
            fight = (rng.random(A.size) < eps) & (n_g[A] > 0) & (n_g[Bq] > 0)
            if fight.any():
                if conflict == "coin":
                    pa = np.full(A.size, 0.5)
                elif conflict == "S":
                    S = n_g / n0 * G
                    pa = np.clip(0.5 * (1.0 + S[A] - S[Bq]), 0, 1)
                elif conflict == "G":
                    pa = np.clip(0.5 * (1.0 + G[A] - G[Bq]), 0, 1)
                awin = rng.random(A.size) < pa
                W = np.where(awin, A, Bq)[fight]
                L = np.where(awin, Bq, A)[fight]
                keep = ~np.isin(grp, L)
                newg, newE, newl = [grp[keep]], [E[keep]], [lab[keep]] if neutral else None
                for w, l in zip(W, L):
                    sel = grp == w
                    newg.append(np.full(int(sel.sum()), l))
                    newE.append(E[sel])
                    if neutral:
                        newl.append(lab[sel])
                grp, E = np.concatenate(newg), np.concatenate(newE)
                if neutral:
                    lab = np.concatenate(newl)
                out["conflicts"] += int(fight.sum())
        if t >= 0:
            n_g = np.bincount(grp, minlength=N)
            occ = n_g > 0
            out["ext"] += int((was_occ & ~occ).sum())
            out["recol"] += int((~was_occ & occ).sum())
            was_occ = occ
            out["pop"][t] = grp.size
            out["meanG"][t] = G.mean()
            out["births"][t] = nb
            out["deaths"][t] = nd
            out["occ"][t] = occ.sum()
            if neutral:
                out["freq"][t] = np.bincount(lab, minlength=3) / max(lab.size, 1)
            if record_groups:
                out["n_g"][t] = n_g
                out["G_g"][t] = G
        else:
            was_occ = np.bincount(grp, minlength=N) > 0
        if grp.size == 0:
            out["extinct_at"] = t
            break
    return out


def summary(o, T0=None):
    T = len(o["pop"])
    T0 = T // 2 if T0 is None else T0
    pop = o["pop"][T0:]
    return dict(mean_n=float(pop.mean() / 128), b=float(o["births"][T0:].sum() / pop.sum()),
                d=float(o["deaths"][T0:].sum() / pop.sum()), G=float(o["meanG"][T0:].mean()),
                occ=float(o["occ"][T0:].mean()), ext=o["ext"], recol=o["recol"])
