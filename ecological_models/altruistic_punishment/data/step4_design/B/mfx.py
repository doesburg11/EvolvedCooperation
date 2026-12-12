import numpy as np
from meanfield2 import step
x = np.zeros(16); x[1:12] = 32 / 11.0; G = 0.5
for t in range(20000):
    x, G, b, n = step(x, G, 0.25)
print("stationary energy distribution of a restrainer group at the fixed point (energy: expected members):")
for j, v in enumerate(x):
    if v > 1e-9: print(f"  E={j*0.25:.2f}: {v:.4f}  ({v/x.sum():.4f})")
print("sum", x.sum(), "G", G, "mean E", (np.arange(16)*0.25*x).sum()/x.sum())
open('meanfield_x.py','w').write("import numpy as np\nXSTAT = np.array(%r)\n" % (list(map(float, x)),))
