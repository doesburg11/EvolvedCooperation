"""Single-type isolated restrainer groups: death hazard of individuals by age since last split (parent and child are
exchangeable after an even split, so 'age' = periods since the individual's last split or birth)."""
import numpy as np
rng = np.random.default_rng(0)
B, m0, sd, a, n0, r = 2.5, 0.325, 1.0, 0.25, 32, 0.5
N = 128
grp = np.repeat(np.arange(N), 32); E = rng.uniform(B / 2, B, grp.size); age = np.zeros(grp.size, int); G = np.full(N, 0.5)
dead = np.zeros(40); risk = np.zeros(40)
for t in range(3000):
    d = np.bincount(grp, minlength=N) * a / n0
    E = E + 2 * a * G[grp] - m0 + sd * rng.standard_normal(E.size)
    G = np.clip(G + r * G * (1 - G) - d * G, 0, 1)
    alive = E > 0
    if t > 500:
        ag = np.minimum(age, 39)
        risk += np.bincount(ag, minlength=40); dead += np.bincount(ag[~alive], minlength=40)
    grp, E, age = grp[alive], E[alive], age[alive] + 1
    born = E >= B
    E[born] *= 0.5; age[born] = 0
    grp = np.concatenate([grp, grp[born]]); E = np.concatenate([E, E[born]]); age = np.concatenate([age, np.zeros(born.sum(), int)])
print("death hazard by periods since last split (0,1,2,3,5,10,20):", np.round((dead / risk)[[0, 1, 2, 3, 5, 10, 20]], 3), "overall", round(dead.sum() / risk.sum(), 3))
