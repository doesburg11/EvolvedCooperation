"""Scratch simulator for step-4 design (angle A, minimal change).

ALLOWED USES ONLY: single-type groups (one grazing rate, no punishment, no mutation) and
type-neutral populations (all types graze at the same rate, no punishment, coin conflicts).
There is no punishment code in this file, and simulate() refuses any run in which two
different grazing rates could be present.
"""
import numpy as np


def simulate(N=128, K=32, a=(0.25, 0.25, 0.25), W0=1.0, M=1.25, Bp=2.5, r=0.5, m=0.01, mu_b=0.0,
             eps=0.0, T=2000, seed=0, start="mono", n0=None, cap=None, G0=1.0, luck="exp",
             lucky_W0=True, conflict="coin", realized_removal=True, burn=None, record_groups=False,
             e0_mode="upper"):
    a = np.asarray(a, float)
    if len(set(a.tolist())) != 1:
        raise ValueError("forbidden: two grazing rates in one run (mixed-type dilemma)")
    if conflict not in ("coin", "grass_single", "none"):
        raise ValueError(conflict)
    if conflict == "grass_single" and mu_b > 0:
        raise ValueError("grass-decided conflict only for single-type runs without mutation")
    rng = np.random.default_rng(seed)
    n0 = K if n0 is None else n0
    cap = 4 * max(K, n0) if cap is None else cap
    types = np.zeros((N, cap), np.int8)
    if start == "common":
        types[:] = 2
    elif start == "foothold":
        types[:] = 1
        types[0] = 2
    alive = np.zeros((N, cap), bool)
    alive[:, :n0] = True
    if e0_mode == "upper":      # uniform on [Bp, 2Bp)
        E = Bp + rng.random((N, cap)) * Bp
    elif e0_mode == "tent":     # triangular on (0, 2Bp), mode Bp
        E = Bp * (rng.random((N, cap)) + rng.random((N, cap)))
    elif e0_mode == "newborn":  # everyone at Bp
        E = np.full((N, cap), float(Bp))
    else:                        # uniform on [0, 2Bp)
        E = rng.random((N, cap)) * 2 * Bp
    E[~alive] = 0.0
    G = np.full(N, G0)
    burn = T // 2 if burn is None else burn
    out = dict(pop=np.zeros(T), G=np.zeros(T), births=np.zeros(T), deaths=np.zeros(T), empty=np.zeros(T),
               nmin=np.zeros(T), nmax=np.zeros(T), nsd=np.zeros(T), freq=np.zeros((T, 3)), ration=0,
               deficit_sum=0.0, deficit_n=0, ext_events=0, conflicts=0)
    if record_groups:
        out["n_g"] = np.zeros((T, N), np.int32)
        out["G_g"] = np.zeros((T, N), np.float32)
    rows = np.arange(N)
    for t in range(T):
        n = alive.sum(1)
        if luck == "exp":
            xi = rng.exponential(1.0, (N, cap))
        elif luck == "coin":
            xi = 2.0 * (rng.random((N, cap)) < 0.5)
        elif luck == "unif":
            xi = 2.0 * rng.random((N, cap))
        elif luck == "none":
            xi = np.ones((N, cap))
        else:
            raise ValueError(luck)
        xi = xi * alive
        rate = a[types] * alive
        q = rate * xi / K
        phi = q.sum(1)
        over = phi > 1.0
        if over.any():
            out["ration"] += int(over.sum())
            q[over] /= phi[over][:, None]
            phi = np.minimum(phi, 1.0)
        harv = 2.0 * K * q * G[:, None]
        base = W0 * (xi if lucky_W0 else alive)
        income = (base + harv - M) * alive
        if realized_removal:
            G = np.minimum(1.0, G + r * G * (1 - G) - phi * G)
        else:
            phi_e = np.minimum(1.0, rate.sum(1) / K)
            G = np.minimum(1.0, G + r * G * (1 - G) - phi_e * G)
        E = E + income
        dead = alive & (E <= 0)
        nd = int(dead.sum())
        if t >= burn and nd:
            out["deficit_sum"] += float(-E[dead].sum())
            out["deficit_n"] += nd
        alive &= ~dead
        E[dead] = 0.0
        born = alive & (E >= 2 * Bp)
        g, i = np.nonzero(born)
        nb = g.size
        if nb:
            E[g, i] -= Bp
            child = types[g, i].copy()
            if mu_b > 0:
                mut = rng.random(nb) < mu_b
                shift = rng.integers(1, 3, nb).astype(np.int8)
                child = np.where(mut, (child + shift) % 3, child).astype(np.int8)
            tg = g.copy()
            if m > 0 and N > 1:
                disp = rng.random(nb) < m
                go = rng.integers(0, N - 1, nb)
                go = go + (go >= g)
                tg = np.where(disp, go, g)
            order = np.argsort(tg, kind="stable")
            tg_s, child_s = tg[order], child[order]
            first = np.searchsorted(tg_s, tg_s, side="left")
            rank = np.arange(nb) - first
            free = np.argsort(alive, axis=1, kind="stable")  # dead slots first
            nfree = cap - alive.sum(1)
            if np.any(rank >= nfree[tg_s]):
                raise RuntimeError("capacity overflow")
            slot = free[tg_s, rank]
            alive[tg_s, slot] = True
            E[tg_s, slot] = Bp
            types[tg_s, slot] = child_s
        if eps > 0 and conflict != "none":
            perm = rng.permutation(N)
            A, Bg = perm[0::2], perm[1::2]
            nn = alive.sum(1)
            fight = (rng.random(A.size) < eps) & (nn[A] > 0) & (nn[Bg] > 0)
            if conflict == "coin":
                pa = np.full(A.size, 0.5)
            else:
                pa = 0.5 * (1 + G[A] - G[Bg])
            aw = rng.random(A.size) < pa
            w = np.where(aw, A, Bg)[fight]
            l = np.where(aw, Bg, A)[fight]
            types[l] = types[w]
            E[l] = E[w]
            alive[l] = alive[w]
            out["conflicts"] += int(w.size)
        n2 = alive.sum(1)
        out["ext_events"] += int(((n > 0) & (n2 == 0)).sum())
        tot = n2.sum()
        out["pop"][t] = tot
        out["G"][t] = G.mean()
        out["births"][t] = nb
        out["deaths"][t] = nd
        out["empty"][t] = (n2 == 0).sum()
        out["nmin"][t] = n2.min()
        out["nmax"][t] = n2.max()
        out["nsd"][t] = n2.std()
        if tot:
            cnt = np.bincount(types[alive], minlength=3)
            out["freq"][t] = cnt[[0, 2, 1]] / tot  # C, P, D
        if record_groups:
            out["n_g"][t] = n2
            out["G_g"][t] = G
    return out


def summary(o, N, burn=None):
    T = o["pop"].size
    burn = T // 2 if burn is None else burn
    s = slice(burn, T)
    pop = o["pop"][s]
    # births per individual per period: births in period t over population at end of t-1
    prev = o["pop"][burn - 1:T - 1]
    return dict(
        n_mean=pop.mean() / N, G_mean=o["G"][s].mean(), b=o["births"][s].sum() / prev.sum(),
        d=o["deaths"][s].sum() / prev.sum(), n_sd_between=o["nsd"][s].mean(), nmin=o["nmin"][s].min(),
        nmax=o["nmax"].max(), empty_frac=o["empty"][s].mean() / N, ext_events=o["ext_events"],
        ration=o["ration"], deficit=(o["deficit_sum"] / max(1, o["deficit_n"])),
    )
