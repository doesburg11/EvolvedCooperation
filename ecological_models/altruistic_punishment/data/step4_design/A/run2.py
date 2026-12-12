import sys, time
import numpy as np
sys.path.insert(0, "/tmp/claude-1000/s/124401607602/scratchpad/step4_design/A")
from sim import simulate, summary
# isolated single-type groups: when do extinctions happen; effect of G0; realized vs expected removal
for name, a in (("C", 0.25), ("D", 0.45)):
    for G0 in (1.0, 0.5):
        for rr in (True, False):
            o = simulate(N=512, K=32, a=(a, a, a), W0=1.0, M=1.25, Bp=2.5, m=0.0, eps=0.0, T=3000, seed=2, G0=G0,
                         realized_removal=rr, record_groups=True)
            s = summary(o, 512, burn=500)
            ng = o["n_g"]; Gg = o["G_g"]
            ext_t = np.argmax(ng == 0, axis=0); ext_t = ext_t[(ng == 0).any(0)]
            print(name, "G0", G0, "realized" if rr else "expected", "n", round(s["n_mean"], 2), "G", round(s["G_mean"], 3),
                  "b", round(s["b"], 4), "sd_n(between)", round(s["n_sd_between"], 2),
                  "sd_G(between, t>500)", round(float(Gg[500:].std(axis=1).mean()), 3),
                  "peak mean n first 200", round(float(ng[:200].mean(1).max()), 1), "at t", int(ng[:200].mean(1).argmax()),
                  "min mean n first 300", round(float(ng[:300].mean(1).min()), 1),
                  "n extinct groups", ext_t.size, "ext times", np.sort(ext_t)[:12], "ration", o["ration"], flush=True)
