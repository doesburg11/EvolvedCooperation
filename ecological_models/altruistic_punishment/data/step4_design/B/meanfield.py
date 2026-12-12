"""Deterministic structured mean-field of a SINGLE-TYPE group (infinite-population limit of the energy lattice).
State: x[j] = expected number of members with energy j*0.25 (j = 1..Jmax), grass G.
Each period: a member eats (prob pi = 2 a G, +1.0) or not, pays M = 0.25; dies at E <= 0; at E >= B splits (child E0, parent E - E0).
Grass: G <- max(Gmin, G + r G (1 - G) - meals / (2 n0)).
"""
import numpy as np
np.set_printoptions(linewidth=200, precision=4, suppress=True)

def step(x, G, a, r=0.5, n0=32, M=1, q=4, Bj=10, E0j=5, Gmin=0.01):
    J = x.size  # index j = energy in units of 0.25, j=0 unused (dead)
    n = x.sum()
    demand = a * n / n0
    sc = 1.0 / demand if demand > 1 else 1.0
    pi = 2 * a * G * sc
    meals = pi * n
    new = np.zeros(J + q)
    # eat: j -> j + q - M ; not eat: j -> j - M
    new[q - M: q - M + J] += pi * x
    new[:J - M] += (1 - pi) * x[M:]     # j - M ; j=M.. ; j - M = 0 -> dead (index 0 dropped below)
    new[0] = 0.0
    # births: any j >= Bj -> parent j - E0j, child E0j   (single pass is enough: j - E0j < Bj since j < Bj + q)
    born = new[Bj:].copy()
    new[Bj:] = 0.0
    new[Bj - E0j: Bj - E0j + born.size] += born
    new[E0j] += born.sum()
    G2 = max(Gmin, min(1.0, G + r * G * (1 - G) - meals / (2 * n0)))
    return new[:J], G2, born.sum(), n

def run(a, n_start, G_start, T=4000, label=""):
    J = 20
    x = np.zeros(J); x[5:10] = n_start / 5.0
    G = G_start
    ns, Gs = [], []
    for t in range(T):
        x, G, b, n = step(x, G, a)
        ns.append(x.sum()); Gs.append(G)
    ns, Gs = np.array(ns), np.array(Gs)
    tail_n, tail_G = ns[-500:], Gs[-500:]
    print(f"{label}: a={a}: last 500 periods n mean {tail_n.mean():.2f} min {tail_n.min():.2f} max {tail_n.max():.2f}; "
          f"G mean {tail_G.mean():.4f} min {tail_G.min():.4f} max {tail_G.max():.4f}")
    return ns, Gs

for a, lab, n_s, G_s in ((0.25, "restrainers", 32, 0.5), (0.45, "over-grazers", 26, 0.278), (0.25, "restrainers perturbed", 16, 0.9), (0.45, "over-grazers perturbed", 2, 1.0)):
    ns, Gs = run(a, n_s, G_s, label=lab)
    # amplitude of oscillation over time
    for (lo, hi) in ((0, 100), (100, 300), (300, 1000), (1000, 2000), (3000, 4000)):
        print(f"    periods {lo}-{hi}: n range {ns[lo:hi].min():.2f}-{ns[lo:hi].max():.2f}, G range {Gs[lo:hi].min():.4f}-{Gs[lo:hi].max():.4f}")

# numerical Jacobian spectral radius at the fixed point (find fixed point by damped iteration for restrainers; for over-grazers via Newton on averaged map)
def fixed_point_and_radius(a, n_guess, G_guess):
    from scipy.optimize import fsolve
    J = 20
    def F(z):
        x = np.abs(z[:J]); G = z[J]
        x2, G2, _, _ = step(x, G, a, Gmin=0.0)
        return np.concatenate([x2 - x, [G2 - G]])
    x0 = np.zeros(J); x0[1:13] = n_guess / 12.0
    z0 = np.concatenate([x0, [G_guess]])
    z, info, ier, msg = fsolve(F, z0, full_output=True, xtol=1e-13)
    x = np.abs(z[:J]); G = z[J]
    # Jacobian by finite differences
    def Fmap(z):
        x2, G2, _, _ = step(np.maximum(z[:J], 0), z[J], a, Gmin=0.0)
        return np.concatenate([x2, [G2]])
    zz = np.concatenate([x, [G]])
    Jm = np.zeros((J + 1, J + 1))
    h = 1e-7
    f0 = Fmap(zz)
    for i in range(J + 1):
        zp = zz.copy(); zp[i] += h
        Jm[:, i] = (Fmap(zp) - f0) / h
    ev = np.linalg.eigvals(Jm)
    k = np.argsort(-np.abs(ev))[:4]
    print(f"a={a}: fixed point n*={x.sum():.3f}, G*={G:.4f} (ier={ier}); leading |eigenvalues| {np.abs(ev[k])}, args {np.angle(ev[k])}")
    lead = ev[k[0]]
    if abs(np.angle(lead)) > 1e-6:
        print(f"    oscillation period {2*np.pi/abs(np.angle(lead)):.1f} periods; amplitude factor per period {abs(lead):.4f}")
    # births per individual per period at the fixed point
    x2, G2, b, n = step(x, G, a, Gmin=0.0)
    print(f"    births per individual per period at the fixed point: {b / n:.4f}; mean energy {np.dot(np.arange(J)*0.25, x)/x.sum():.3f}")
    return x, G

try:
    fixed_point_and_radius(0.25, 32, 0.5)
    fixed_point_and_radius(0.45, 26, 0.278)
except Exception as ex:
    print("fixed point failed:", ex)
