# Design B structured mean-field (single type), with k substeps per period to test time-step dependence.
import numpy as np, sys
def make(a, k=1, B=2.5, E0=1.25, M=0.25, r=0.5, n0=32, floor=1/64):
    u = M/k                      # lattice unit
    L = int(round(B/u))          # birth at level L
    c = int(round(E0/u))
    up = int(round(1.0/u)) - 1   # net levels on a meal
    def step(x, G):
        pi = min(1.0, 2*a*G/k)
        y = np.zeros(L+up+1)
        idx = np.arange(1, L)
        # x holds levels 1..L-1 (index i-1)
        np.add.at(y, idx+up, x*pi)
        np.add.at(y, idx-1, x*(1-pi))
        meals = x.sum()*pi
        y[0] = 0.0
        new = np.zeros(L-1)
        new += y[1:L]
        bs = 0.0
        for lv in range(L, L+up+1):
            m_ = y[lv]
            if m_ == 0: continue
            bs += m_
            p = lv - c
            assert p < L
            new[p-1] += m_; new[c-1] += m_
        G2 = G + (r*G*(1-G))/k - meals/(2*n0)
        G2 = min(1.0, max(floor, G2))
        return new, G2, bs
    return step, L
def analyse(a, k):
    step, L = make(a, k)
    Gs = 0.25/(2*a); ns = 32*0.5*(1-Gs)/a
    # stationary energy shape at fixed G*: power iterate, renormalise
    x = np.ones(L-1); 
    for _ in range(20000):
        x, _, _ = step(x, Gs); x *= ns/x.sum()
    z0 = np.append(x, Gs)
    def F(z):
        x2, G2, _ = step(z[:-1], z[-1]); return np.append(x2, G2)
    # Newton refine
    for _ in range(50):
        J = np.zeros((L, L)); f0 = F(z0); h = 1e-6
        for j in range(L):
            zz = z0.copy(); zz[j] += h; J[:, j] = (F(zz)-f0)/h
        dz = np.linalg.solve(J-np.eye(L), -(f0-z0)); z0 = z0+dz
        if np.abs(dz).max() < 1e-12: break
    ev = np.linalg.eigvals(J)
    lead = ev[np.argmax(np.abs(ev))]
    mod = abs(lead)**k
    per = 2*np.pi/abs(np.angle(lead))/k if abs(np.angle(lead))>1e-9 else np.inf
    _,_,bs = step(z0[:-1], z0[-1])
    # iterate from perturbed start to see cycle range (per period)
    z = z0.copy(); z[:-1] *= 1.1
    ns_, Gs_ = [], []
    for t in range(6000*k):
        x2, G2, _ = step(z[:-1], z[-1]); z = np.append(x2, G2)
        if t > 5000*k: ns_.append(x2.sum()); Gs_.append(G2)
    return dict(a=a, k=k, n=z0[:-1].sum(), G=z0[-1], mod_per_period=mod, period=per, births_pp=bs/z0[:-1].sum()*k,
                cyc_n=(min(ns_), max(ns_)), cyc_G=(min(Gs_), max(Gs_)))
for a in (0.25, 0.45):
    for k in (1, 2, 4, 8):
        print(analyse(a, k))
