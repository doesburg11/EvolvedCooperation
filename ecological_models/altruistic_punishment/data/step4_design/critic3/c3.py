# Critic 3. ALLOWED only: isolated single-type groups (no punishment, no mutation, no mixing), closed form.
import sys, numpy as np
from math import comb
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/C")
from world import simulate
T=3000
def iso(a, seed):
    o = simulate(a=a, m0=0.325, sd=1.0, B=2.5, m=0.0, eps=0.0, conflict="none", T=T, seed=seed, burn=200, record_groups=True)
    return o["n_g"][T//2:], o["G_g"][T//2:]
nR, GR = iso(0.25, 11); nO, GO = iso(0.45, 12)   # two separate single-type worlds
rng = np.random.default_rng(0)
def pairs(n1,G1,n2,G2,K=400000):
    i = rng.integers(0,n1.shape[0],K); g1 = rng.integers(0,128,K); j = rng.integers(0,n2.shape[0],K); g2 = rng.integers(0,128,K)
    a,b,c,d = n1[i,g1],G1[i,g1],n2[j,g2],G2[j,g2]
    ok = (a>0)&(c>0); return a[ok],b[ok],c[ok],d[ok]
for name,(x,y) in dict(RvsO=((nR,GR),(nO,GO)), RvsR=((nR,GR),(nR,GR)), OvsO=((nO,GO),(nO,GO))).items():
    a,b,c,d = pairs(*x,*y)
    pG = np.clip(0.5*(1+b-d),0,1); pS = np.clip(0.5*(1+a*b/32-c*d/32),0,1); pN = a/(a+c)
    print(name, "win prob first group: grass %.3f (sd %.3f)  S %.3f (sd %.3f)  numbers %.3f (sd %.3f)"%(pG.mean(),pG.std(),pS.mean(),pS.std(),pN.mean(),pN.std()))
    # expected size ratio winner/loser, and prob the winner is less than half the loser's size
    for lab,p in (("grass",pG),("S",pS),("numbers",pN),("coin",np.full(a.size,.5))):
        small = p*(a<0.5*c)+(1-p)*(c<0.5*a)
        ew = p*a+(1-p)*c; el = p*c+(1-p)*a
        print("    %-7s winner mean n %.1f loser mean n %.1f  P(winner < half loser) %.3f  net members per conflict %+.2f"%(lab,ew.mean(),el.mean(),small.mean(),(ew-el).mean()))
for nm,n,G in (("R",nR,GR),("O",nO,GO)):
    occ=n>0; print(nm,"mean n %.2f sd %.2f G %.3f corr(n,G) %.2f  share n<8: %.4f  empty %.4f  S mean %.3f"%(n[occ].mean(),n[occ].std(),G[occ].mean(),np.corrcoef(n[occ],G[occ])[0,1],(n[occ]<8).mean(),1-occ.mean(),(n[occ]*G[occ]/32).mean()))
# closed form 1: weighting. group share f of D territories that gives individual share = bar
for lab,nd,nc in (("A/C sizes 25 vs 32",24.9,31.8),("B per-patch 18.75 (incl. empties) vs 29.3",18.75,29.3)):
    for bar in (0.237,0.233):
        f = bar*nc/(nd+bar*(nc-nd)); print("weighting:",lab,"bar",bar,"-> territory share",round(f,3))
# closed form 2: foothold bound
for q in (0.365/0.635, 0.395/0.605, 0.385/0.615):
    p=1-q; print("foothold: survive prob %.3f  P(>=15/20) = %.5f"%(p, sum(comb(20,k)*p**k*(1-p)**(20-k) for k in range(15,21))))
# closed form 3: neutral relaxation
for lab,b,Tt in (("A",0.072,8600),("B",0.0533,11700),("C",0.1424,6500)):
    tau=1/(1.5*0.02*b); print("neutral relax",lab,"tau %.0f periods; T/2 = %.1f tau; residual of all-P start in D at T/2: %.5f"%(tau,Tt/2/tau,(1/3)*np.exp(-Tt/2/tau)))
# closed form 4: standing load of punished mutant defectors: influx mu_b/2 per birth * b * lifetime
for lab,b,L in (("A",0.072,4),("C",0.142,2.5),("B",0.0533,4)):
    print("mutant D load",lab, round(0.01*b*L,5), " (step 3: ~0.19 total D)")
