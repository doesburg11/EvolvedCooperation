import sys, time
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary
# isolated single-type groups (no dispersal, no conflict, no mutation), variant B (W0 kept, lucky), B'=2.5, M=1.25
t0 = time.time()
for name, a in (("all-restrainer", 0.25), ("all-over-grazer", 0.45)):
    for M in (1.25,):
        for Bp in (2.5, 1.6, 1.0):
            o = simulate(N=128, K=32, a=(a, a, a), W0=1.0, M=M, Bp=Bp, m=0.0, eps=0.0, T=2000, seed=1)
            s = summary(o, 128)
            print(name, "M", M, "Bp", Bp, {k: (round(float(v), 4)) for k, v in s.items()}, flush=True)
print("secs", time.time() - t0)
