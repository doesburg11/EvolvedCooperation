from st import run
import numpy as np
P='/home/doesburg'
for name,kw in [('A',dict(variant='A',M=1.2687)),('C',dict(variant='C',M=1.325,sigma=1.0))]:
    for a in (0.25,0.45):
        o=run(a=a,T=4000,**kw)
        print(name,a,{k:(round(float(v),4) if k!='ext' else v) for k,v in o.items() if k not in('ns','Gs')},flush=True)
        np.savez(f'stat_{name}_{a}.npz',ns=o['ns'][::7],Gs=o['Gs'][::7])
