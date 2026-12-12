"""Critic 1 scratch: ISOLATED SINGLE-TYPE groups only (one grazing rate, no punishment, no mutation, no types).
Variants: A (exp multiplicative luck, threshold 2B pay B), C (gaussian additive, split at B),
MORT (deterministic income, background mortality d0, split at B)."""
import numpy as np, sys
def run(variant, a, Ng=128, T=3000, seed=0, K=32, B=2.5, W0=1.0, M=None, sigma=1.0, d0=0.0, n_start=32, G0=0.5, cap=400, r=0.5, rec_from=1000):
    rng=np.random.default_rng(seed)
    alive=np.zeros((Ng,cap),bool); alive[:,:n_start]=True
    if variant=='A': E=B*(rng.random((Ng,cap))+rng.random((Ng,cap)))
    else: E=B/2+rng.random((Ng,cap))*B/2
    G=np.full(Ng,G0)
    births=0; indper=0; ns=[]; Gs=[]; extinct_at=np.full(Ng,-1)
    for t in range(T):
        n=alive.sum(1)
        if variant=='A':
            xi=rng.exponential(1.0,(Ng,cap))*alive
            q=a*xi/K; phi=q.sum(1); sc=np.where(phi>1,1/np.maximum(phi,1e-12),1.0)
            q=q*sc[:,None]; phi=np.minimum(phi,1)
            F=xi*W0+2*K*q*G[:,None]
            E=E+np.where(alive,F-M,0)
            G=np.minimum(1,G+r*G*(1-G)-phi*G)
        else:
            d=a*n/K; rho=np.minimum(1,1/np.maximum(d,1e-12))
            y=2*a*rho*G
            noise=sigma*rng.standard_normal((Ng,cap)) if sigma>0 else 0.0
            E=E+np.where(alive,W0+y[:,None]-M+noise,0)
            G=np.clip(G+r*G*(1-G)-rho*d*G,0,1)
        dead=alive&(E<=0)
        if d0>0: dead|=alive&(rng.random((Ng,cap))<d0)
        alive&=~dead
        thr=2*B if variant=='A' else B
        par=alive&(E>=thr)
        nb=par.sum(1)
        if nb.any():
            for g in np.nonzero(nb)[0]:
                pi=np.nonzero(par[g])[0]; free=np.nonzero(~alive[g])[0][:pi.size]
                if free.size<pi.size: raise RuntimeError('cap')
                if variant=='A':
                    E[g,pi]-=B; E[g,free]=B
                else:
                    E[g,pi]/=2; E[g,free]=E[g,pi]
                alive[g,free]=True
        n2=alive.sum(1)
        newly=(n2==0)&(extinct_at<0); extinct_at[newly]=t
        if t>=rec_from:
            births+=nb.sum(); indper+=n.sum(); ns.append(n2.copy()); Gs.append(G.copy())
    ns=np.array(ns); Gs=np.array(Gs)
    occ=ns>0
    return dict(size=ns[occ].mean(), sd=ns[occ].std(), grass=Gs[occ].mean(), gw=(Gs*ns).sum()/ns.sum(), b=births/max(indper,1), ext=int((extinct_at>=0).sum()), ns=ns, Gs=Gs)
if __name__=='__main__':
    pass
