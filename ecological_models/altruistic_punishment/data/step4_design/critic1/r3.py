from st import run
import numpy as np
# background mortality alternative: deterministic income, random death d0, even split at B.
# M set by bisection so restrainer group mean size ~32 (single-type, isolated).
def cal(d0,sigma):
    lo,hi=0.2,1.4
    for _ in range(9):
        M=(lo+hi)/2
        o=run('C',0.25,Ng=64,T=1500,rec_from=500,M=M,sigma=sigma,d0=d0)
        if o['size']>32: lo=M
        else: hi=M
    return M
for d0,sigma in [(0.31,0.0),(0.15,0.0),(0.31,0.3),(0.15,0.3)]:
    M=cal(d0,sigma)
    for a in (0.25,0.45):
        o=run('C',a,T=3000,M=M,sigma=sigma,d0=d0,n_start=32 if a==.25 else 25,G0=.5 if a==.25 else .29)
        print('d0',d0,'sigma',sigma,'M %.3f'%M,'a',a,{k:(round(float(v),3) if k!='ext' else v) for k,v in o.items() if k not in('ns','Gs')},flush=True)
    # lone over-grazer advantage per generation, closed form: tau=B/(2*nu), lambda=ln2/tau - d
    nu=1+0.25-M; lam=np.log(2)*2*(nu+0.2)/2.5-np.log(2)*2*nu/2.5
    print('   net income at G=.5: %.3f ; mean-field advantage of +0.2 income: %.3f per period = %.2f per generation'%(nu,lam,lam/d0))
