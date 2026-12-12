"""Scratch model for step-4 design B. ONLY single-type or type-neutral populations are run with it.

Guard: simulate() refuses any call in which restrainers and over-grazers could coexist
(aD != aC together with more than one type present or mutation on) and has no punishment code at all.
"""
from __future__ import annotations
import numpy as np

C, D, P = 0, 1, 2


def simulate(N=128, n0=32, aC=0.25, aD=0.45, r=0.5, M=0.25, q=1.0, B=2.5, E0=1.25,
             m=0.01, mu_b=0.0, eps=0.0, T=2000, start="allC", Gmin=1.0 / 64, G0=0.5,
             conflict="size", seed=0, n_init=None, record_groups=False, burn=0,
             init_E="uniform", fission=True):
    rng = np.random.default_rng(seed)
    if n_init is None:
        n_init = n0
    # ---- integrity guard -------------------------------------------------
    neutral = (aD == aC)
    if start in ("allC", "allD"):
        if mu_b != 0.0 and not neutral:
            raise ValueError("forbidden: mutation with distinct grazing types")
    elif start in ("neutral3", "neutral3_foothold"):
        if not neutral:
            raise ValueError("forbidden: mixed types with aD != aC")
    else:
        raise ValueError(start)
    # ----------------------------------------------------------------------
    if np.isscalar(n_init):
        sizes = np.full(N, int(n_init))
    else:
        sizes = np.asarray(n_init, dtype=int)
    grp = np.repeat(np.arange(N), sizes)
    tot = grp.size
    if start == "allC":
        typ = np.full(tot, C, dtype=np.int8)
    elif start == "allD":
        typ = np.full(tot, D, dtype=np.int8)
    elif start == "neutral3_foothold":  # labels only: patch 0 labelled P, the rest labelled D
        typ = np.where(grp == 0, P, D).astype(np.int8)
    else:  # neutral3: all P at start (the 'common' start), labels only
        typ = np.full(tot, P, dtype=np.int8)
    if init_E == "uniform":
        E = E0 + rng.random(tot) * (B - E0)
    elif init_E == "u0B":
        E = rng.random(tot) * B
    elif init_E == "lattice":
        E = 0.25 * rng.integers(1, int(round(B / 0.25)), size=tot)
    elif init_E == "stationary":
        from meanfield_x import XSTAT
        pj = XSTAT / XSTAT.sum()
        E = 0.25 * rng.choice(np.arange(pj.size), size=tot, p=pj)
    else:
        E = np.full(tot, float(init_E))
    G = np.full(N, float(G0))
    rate_of = np.array([aC, aD, aC])
    out = dict(n=np.zeros(T), G=np.zeros(T), births=np.zeros(T), deaths=np.zeros(T), occ=np.zeros(T),
               floor=0, demand_gt1=0, conflicts=0, colonisations=0, ext_events=0, fD=np.zeros(T), fP=np.zeros(T), fC=np.zeros(T))
    if record_groups:
        out["ng"] = np.zeros((T, N), dtype=np.int32)
        out["Gg"] = np.zeros((T, N), dtype=np.float32)
    prev_occ = np.bincount(grp, minlength=N) > 0
    for t in range(T):
        # 1 grazing: a meal of size q with probability 2*a*G/q (scaled down if demand exceeds the grass)
        a = rate_of[typ]
        demand = np.bincount(grp, weights=a, minlength=N) / n0  # share of standing grass asked for
        out["demand_gt1"] += int((demand > 1.0).sum())
        pi = 2.0 * a * G[grp] / q
        meal = rng.random(grp.size) < pi
        meals_g = np.bincount(grp, weights=meal, minlength=N)
        # 3 energy
        E = E + q * meal - M
        # 4 grass
        Gn = G + r * G * (1.0 - G) - q * meals_g / (2.0 * n0)
        out["floor"] += int((Gn < Gmin).sum())
        G = np.clip(Gn, Gmin, 1.0)
        # 5 starvation
        alive = E > 1e-12
        nd = int((~alive).sum())
        grp, typ, E = grp[alive], typ[alive], E[alive]
        # 6 births
        born = E >= B - 1e-12
        nb = int(born.sum())
        if nb:
            E[born] -= E0
            cg = grp[born].copy()
            ct = typ[born].copy()
            if mu_b > 0:
                mut = rng.random(nb) < mu_b
                shift = rng.integers(1, 3, size=nb).astype(np.int8)
                ct = np.where(mut, (ct + shift) % 3, ct).astype(np.int8)
            if m > 0 and N > 1:
                disp = rng.random(nb) < m
                go = rng.integers(0, N - 1, size=nb)
                go = go + (go >= cg)
                cg = np.where(disp, go, cg)
            grp = np.concatenate([grp, cg])
            typ = np.concatenate([typ, ct])
            E = np.concatenate([E, np.full(nb, E0)])
        # 7 conflict
        if eps > 0 and N > 1:
            perm = rng.permutation(N)
            A_, B_ = perm[0::2], perm[1::2]
            fight = rng.random(A_.size) < eps
            if fight.any():
                ng = np.bincount(grp, minlength=N)
                for ia, ib in zip(A_[fight], B_[fight]):
                    na, nb_ = ng[ia], ng[ib]
                    if na + nb_ == 0:
                        continue
                    if conflict == "size":
                        pa = na / (na + nb_)
                    elif conflict == "coin":
                        pa = 0.5 if (na > 0 and nb_ > 0) else float(na > 0)
                    elif conflict == "grass":
                        pa = 0.5 * (1 + G[ia] - G[ib]) if (na > 0 and nb_ > 0) else float(na > 0)
                    w, l = (ia, ib) if rng.random() < pa else (ib, ia)
                    out["conflicts"] += 1
                    if ng[l] == 0:
                        out["colonisations"] += 1
                    keep = grp != l
                    grp, typ, E = grp[keep], typ[keep], E[keep]
                    if fission:
                        mem = np.nonzero(grp == w)[0]
                        mv = mem[rng.random(mem.size) < 0.5]
                        grp[mv] = l
                    else:  # literal copy
                        mem = np.nonzero(grp == w)[0]
                        grp = np.concatenate([grp, np.full(mem.size, l)])
                        typ = np.concatenate([typ, typ[mem]])
                        E = np.concatenate([E, E[mem]])
                    ng = np.bincount(grp, minlength=N)
        ng = np.bincount(grp, minlength=N)
        occ = ng > 0
        out["ext_events"] += int((prev_occ & ~occ).sum())
        prev_occ = occ
        out["n"][t] = grp.size
        out["G"][t] = G.mean()
        out["births"][t] = nb
        out["deaths"][t] = nd
        out["occ"][t] = occ.mean()
        if grp.size:
            cnt = np.bincount(typ, minlength=3) / grp.size
            out["fC"][t], out["fD"][t], out["fP"][t] = cnt[C], cnt[D], cnt[P]
        if record_groups:
            out["ng"][t] = ng
            out["Gg"][t] = G
        if grp.size == 0:
            out["extinct_at"] = t
            break
    out["final_E"] = E
    return out
