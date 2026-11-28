# Post-hoc diagnosis (not registered, no new runs): late erosion in rung 5c C2, 6a and 6b, times in rung-5c generation
# units (6a/6b generations / 2, equal births). Reads the saved per-run trajectories.
import numpy as np, glob
L="/home/doesburg/Projects/EvolvedCooperation/ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/"
sets={"5c C2 (all replaced, 2,000 gens)":(L+"rung5c_partial_empathy/data/c2/runs",500,(1501,2000),1),
      "6a (half replaced, 4,000 gens)":(L+"rung6a_overlap/data/runs",1000,(3001,4000),2),
      "6b (half + memory)":(L+"rung6b_memory/data/runs",1000,(3001,4000),2)}
for name,(d,ge,(w0,w1),sc) in sets.items():
    er,held=[],[]
    for f in sorted(glob.glob(d+"/main_test_*.npz")):
        c=np.load(f)["counts"].astype(float)/1000; dd=c[:,0]; a=c[:,1]; coop=1-dd
        (held if coop[w0:w1+1].mean()>=0.8 else er).append((a,1-a-dd,dd,coop))
    print(f"\n{name}: eroded {len(er)}, held {len(held)}")
    # first generation (after the early endpoint) at which coop < 0.8, in birth-scaled 'rung-5c generations'
    drops=[]
    for a,disc,dd,coop in er:
        t=next((g for g in range(ge,len(coop)) if coop[g]<0.8),None)
        if t is None: t=next(g for g in range(len(coop)) if coop[g]<0.8)
        drops.append((t,a,disc,dd,coop))
    ts=np.array([x[0] for x in drops])/sc
    print("  first drop (in rung-5c generation units): median %d, quartiles %d-%d" % (np.median(ts),np.percentile(ts,25),np.percentile(ts,75)))
    for lag5 in (400,200,100,50,0):
        lag=lag5*sc
        rows=[x for x in drops if x[0]-lag>=0]
        A=np.mean([x[1][x[0]-lag] for x in rows]); D=np.mean([x[2][x[0]-lag] for x in rows]); X=np.mean([x[3][x[0]-lag] for x in rows])
        print(f"  {lag5:3d} (5c units) before drop: ALLC {A:.3f} DISC {D:.3f} ALLD {X:.3f}")
    # speed of collapse: generations (5c units) from coop<0.8 to coop<0.5
    sp=[]
    for t,a,disc,dd,coop in drops:
        u=next((g for g in range(t,len(coop)) if coop[g]<0.5),None)
        if u is not None: sp.append((u-t)/sc)
    print("  from <0.8 to <0.5: n %d, median %.0f (5c units); recovered to >=0.8 at end: %d" % (len(sp), np.median(sp) if sp else -1, sum(x[4][-1]>=0.8 for x in drops)))
    # held runs: ALLD fluctuation (mean, 99th pct) in window
    if held:
        Xw=np.concatenate([h[2][w0:w1+1] for h in held]); Aw=np.concatenate([h[0][w0:w1+1] for h in held])
        print(f"  held runs, window: ALLD mean {Xw.mean():.3f} p99 {np.percentile(Xw,99):.3f}; ALLC mean {Aw.mean():.3f} p99 {np.percentile(Aw,99):.3f}")
