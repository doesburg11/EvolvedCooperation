"""How much did the fault in "never-givers" matter? (RESULTS.md, correction of 2026-12-17.)

In world.py a forager gives while its partner's debt is below its limit. At limit 0 that is still true once it has received more gifts than it gave (debt below 0):
the type registered as "never-giver" never gives first, but pays back. Here two altered copies of world.py are made in a temporary folder: one counts the
gifts of limit-0 foragers in the final populations of the screen, the other has a limit 0 that really never gives. Fixed types and short runs only; nothing is re-run or judged.
Needs world.py as it was in the first screen (commit ef65e66); the fault was repaired afterwards. Output in data/limit0_check.txt.

    PYTHONPATH=. ./.conda/bin/python ecological_models/rotting_meat_exchange/limit0_check.py
"""
import json
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from ecological_models.rotting_meat_exchange import world as w

HERE = Path(__file__).parent
assert "never gives, also not when" not in (HERE / "world.py").read_text(), "the fault is repaired; check out world.py at ef65e66"
s = (HERE / "world.py").read_text().replace("cache=True", "cache=False")
c = s.replace("            o[1] += 1\n", "            o[1] += 1\n            o[13] += pop[i, L] == 0\n")
c = c.replace("                o[2] += 1\n", "                o[2] += 1\n                o[14] += pop[i, L] == 0\n")
c = c.replace("            o[13] += 1\n            o[14] += pop[a, PARENT]", "            _ = pop[a, PARENT]")
f = s.replace("LIMIT = np.array([0, 1,", "LIMIT = np.array([-10**9, 1,")
assert c.count("+= pop[i, L] == 0\n") == 3 and "_ = pop[a, PARENT]" in c and "-10**9, 1," in f        # 3: one is in world.py itself
folder = tempfile.mkdtemp()
(Path(folder) / "count_world.py").write_text(c)
(Path(folder) / "fixed_world.py").write_text(f)
sys.path.insert(0, folder)
import count_world as c  # noqa: E402
import fixed_world as fx  # noqa: E402

R = HERE / "data" / "screen" / "runs.jsonl"


def count(a):
    eco,arm,final=a
    p=np.zeros((c.MAXN,c.COLUMNS),np.int64); p[:len(final)]=final
    _,_,o,_=c.run(p,len(final),eco,10000,950000,mutation=0.02,shuffled='shuffled' in arm)
    return eco,arm,o[0,8]/o[0,0],o[0,14]/max(o[0,13],1),o[0,2]/o[0,1],o[0,14]/max(o[0,2],1)


def births(a):
    which,eco,limit,sh,seed=a
    m=w if which=='as run' else fx
    home=(1,limit,2)
    new=[(1,0,2)] if limit else [(1,1,2),(1,2,2),(1,3,2)]
    cast=np.array([(0,*home)]+[(0.01,*t) for t in new],float); cast[0,0]=1-cast[1:,0].sum()
    p=m.population(200,home,seed)
    _,d,_,y=m.run(p,200,eco,1_000_000,seed,shuffled=sh,cast=cast); assert d==1_000_000
    r=y[:,1]/y[:,0]
    return (r[1:]/r[0]).tolist()


if __name__=='__main__':
    jobs=[]
    for l in open(R):
        r=json.loads(l)
        if r['arm'] in('memory','shuffled','rare') and r['seed']<4: jobs.append((tuple(r['eco']),r['arm'],r['final']))
    best=lambda e:e[0]>=20 and e[1]==1
    with ProcessPoolExecutor(28) as P:
        z=list(P.map(count,jobs))
        for arm in('memory','shuffled','rare'):
            for g in(True,False):
                v=np.array([x[2:] for x in z if x[1]==arm and best(x[0])==g]).mean(0)
                print(arm,'8 best' if g else 'other 16','| share limit-0 %.2f, they take %.2f of their chances, everybody %.2f, share of all gifts from them %.2f'%tuple(v))
        keys=[(k,e,l,sh,960000+s) for k in('as run','fixed') for e in w.ECOLOGIES for l in(0,1,2,3,4) for sh in(False,True) for s in range(3)]
        b=dict(zip(keys,P.map(births,keys)))
    for sh in(False,True):
        for l in(1,2,3,4,0):
            for g in(True,False):
                t=[]
                for k in('as run','fixed'):
                    m=np.array([np.mean([b[k,e,l,sh,960000+s] for s in range(3)],0) for e in w.ECOLOGIES if best(e)==g])
                    t.append(f'{k} {m.min():.2f}-{m.max():.2f} (mean {m.mean():.2f})')
                print('shuffled' if sh else 'memory', f'residents limit {l}', '8 best' if g else 'other 16', '| newcomer', 'never-giver' if l else 'givers', ':', '; '.join(t))
