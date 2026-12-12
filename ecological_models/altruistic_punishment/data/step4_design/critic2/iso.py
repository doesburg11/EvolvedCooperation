# Independent scratch simulator: ISOLATED SINGLE-TYPE groups only (one grazing rate, no punishment, no mutation).
import numpy as np, sys, time
def run(design, a, N=256, T=4000, seed=0, n_init=32, G_init=0.5, k=1, floor=1/64, ration=False, cap=400,
        M=None, sigma=1.0, K=32, rec=False):
    rng = np.random.default_rng(seed)
    alive = np.zeros((N, cap), bool); alive[:, :n_init] = True
    B = 2.5
    if design == 'B':
        E = np.floor(rng.random((N, cap))*10)*0.25 + 0.25 if False else rng.random((N,cap))*B
        E = np.ceil(E/0.25*k)*0.25/k   # on lattice, >0
    elif design == 'A':
        E = B*(rng.random((N,cap))+rng.random((N,cap)))
        M = 1.2687 if M is None else M
    elif design == 'C':
        E = B/2 + rng.random((N,cap))*B/2
        M = 1.325 if M is None else M
    G = np.full(N, G_init)
    ext_t = np.full(N, -1)
    births = deaths = indper = 0
    ns = []; Gs = []; nmax = 0; lost_energy = 0.0; floorhits = 0
    for t in range(T*k):
        n = alive.sum(1)
        if design == 'B':
            pi = np.minimum(1.0, 2*a*G/k)
            meal = (rng.random((N, cap)) < pi[:, None]) & alive
            meals = meal.sum(1)
            if ration:  # cannot eat more than stands: drop excess meals at random
                maxm = np.floor(G*2*K + 1e-9).astype(int)
                over = meals > maxm
                for g in np.nonzero(over)[0]:
                    idx = np.nonzero(meal[g])[0]; drop = rng.choice(idx, meals[g]-maxm[g], replace=False)
                    meal[g, drop] = False
                meals = meal.sum(1)
            E = E + (meal*1.0 - 0.25/k)*alive
            Gn = G + (0.5*G*(1-G))/k - meals/(2*K)
            floorhits += int((Gn < floor).sum())
            G = np.minimum(1.0, np.maximum(floor if not ration else 0.0, Gn))
            if ration: G = np.maximum(G, 1e-3)
            thr, give = B, None
        elif design == 'A':
            xi = rng.exponential(1.0, (N, cap))*alive
            phi = a*xi.sum(1)/K
            sc = np.where(phi > 1, 1/np.maximum(phi,1e-12), 1.0); phi = np.minimum(phi, 1)
            E = E + (xi*(1.0 + 2*a*G[:, None]*sc[:, None]) - M)*alive
            G = np.minimum(1.0, G + 0.5*G*(1-G) - phi*G)
        elif design == 'C':
            d = a*n/K; rho = np.minimum(1.0, 1/np.maximum(d, 1e-12))
            E = E + (1.0 + 2*a*rho[:, None]*G[:, None] - M + sigma*rng.standard_normal((N, cap)))*alive
            G = np.clip(G + 0.5*G*(1-G) - rho*d*G, 0, 1)
        dead = alive & (E <= 1e-12)
        lost_energy += float(-E[dead].sum())
        deaths += int(dead.sum()); alive &= ~dead; E[dead] = 0
        if design == 'A':
            born = alive & (E >= 2*B - 1e-12)
        else:
            born = alive & (E >= B - 1e-12)
        g, i = np.nonzero(born)
        if g.size:
            if design == 'A': E[g, i] -= B; ce = np.full(g.size, B)
            elif design == 'B': E[g, i] -= 1.25; ce = np.full(g.size, 1.25)
            else: ce = E[g, i]/2; E[g, i] = ce
            free = np.argsort(alive, axis=1, kind='stable')
            first = np.searchsorted(g, g, side='left'); rank = np.arange(g.size) - first
            nfree = cap - alive.sum(1)
            if np.any(rank >= nfree[g]): raise RuntimeError('cap')
            s = free[g, rank]; alive[g, s] = True; E[g, s] = ce
            births += g.size
        n2 = alive.sum(1); nmax = max(nmax, n2.max())
        newly = (n2 == 0) & (ext_t < 0); ext_t[newly] = t//k
        if t >= T*k//2:
            indper += n2.sum()
            if t % (10*k) == 0: ns.append(n2.copy()); Gs.append(G.copy())
    ns = np.array(ns, float); Gs = np.array(Gs)
    occ = ns > 0
    ext = ext_t >= 0
    res = dict(design=design, a=a, k=k, floor=floor, ration=ration, ext=int(ext.sum()), N=N,
               med_life=(float(np.median(ext_t[ext])) if ext.any() else None),
               n_mean=float(ns[occ].mean()) if occ.any() else 0, n_sd=float(ns[occ].std()) if occ.any() else 0,
               G_mean=float(Gs[occ].mean()) if occ.any() else 0, G_sd=float(Gs[occ].std()) if occ.any() else 0,
               corr_nG=float(np.corrcoef(ns[occ], Gs[occ])[0,1]) if occ.sum()>10 else None,
               nmax=int(nmax), deficit_per_death=lost_energy/max(1,deaths), floorhits=floorhits)
    if rec: res['ns']=ns; res['Gs']=Gs
    return res
if __name__ == '__main__':
    import json
    jobs = eval(sys.argv[1])
    for j in jobs:
        t0=time.time(); r = run(**j); r['sec']=round(time.time()-t0,1); print(json.dumps(r), flush=True)
