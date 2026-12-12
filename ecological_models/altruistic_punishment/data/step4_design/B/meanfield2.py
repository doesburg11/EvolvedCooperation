import numpy as np
from scipy.optimize import fsolve
np.set_printoptions(linewidth=200, precision=4, suppress=True)

def step(x, G, a, r=0.5, n0=32, M=1, q=4, Bj=10, E0j=5, Gmin=0.0, extra=0.0):
    """extra: additional per-capita energy loss per period, in lattice units is not possible -> handled as lower meal prob? no:
    used only for the closed form check, not here."""
    J = x.size
    n = x.sum()
    demand = a * n / n0
    sc = 1.0 / demand if demand > 1 else 1.0
    pi = 2 * a * G * sc / (q / 4.0)
    meals = pi * n
    new = np.zeros(J + q)
    new[q - M: q - M + J] += pi * x
    new[:J - M] += (1 - pi) * x[M:]
    new[0] = 0.0
    born = new[Bj:].copy()
    new[Bj:] = 0.0
    new[Bj - E0j: Bj - E0j + born.size] += born
    new[E0j] += born.sum()
    G2 = max(Gmin, min(1.0, G + r * G * (1 - G) - (q / 4.0) * meals / (2 * n0)))
    return new[:J], G2, born.sum(), n

def analyse(a, r=0.5, Bj=10, E0j=5, q=4, M=1, verbose=True):
    J = Bj + q + 2
    Gs = (M / 4.0) / (2 * a)
    ns = 32 * r * (1 - Gs) / a
    def F(z):
        x = np.abs(z[:J]); G = z[J]
        x2, G2, _, _ = step(x, G, a, r=r, Bj=Bj, E0j=E0j, q=q, M=M)
        return np.concatenate([x2 - x, [G2 - G]])
    x0 = np.zeros(J); x0[1:Bj + 2] = ns / (Bj + 1.0)
    z, info, ier, msg = fsolve(F, np.concatenate([x0, [Gs]]), full_output=True, xtol=1e-13)
    x = np.abs(z[:J]); G = z[J]
    def Fmap(z):
        x2, G2, _, _ = step(np.maximum(z[:J], 0), z[J], a, r=r, Bj=Bj, E0j=E0j, q=q, M=M)
        return np.concatenate([x2, [G2]])
    zz = np.concatenate([x, [G]])
    Jm = np.zeros((J + 1, J + 1)); h = 1e-7; f0 = Fmap(zz)
    for i in range(J + 1):
        zp = zz.copy(); zp[i] += h
        Jm[:, i] = (Fmap(zp) - f0) / h
    ev = np.linalg.eigvals(Jm)
    lead = ev[np.argmax(np.abs(ev))]
    x2, G2, b, n = step(x, G, a, r=r, Bj=Bj, E0j=E0j, q=q, M=M)
    per = 2 * np.pi / abs(np.angle(lead)) if abs(np.angle(lead)) > 1e-9 else np.inf
    return dict(a=a, n=x.sum(), G=G, lam=abs(lead), period=per, b=b / n, ier=ier, Gclosed=Gs, nclosed=ns)

print("grazing rate a | closed-form G*, n* | solved G*, n* | leading |eigenvalue| | cycle period | births/ind/period")
for a in (0.15, 0.20, 0.25, 0.30, 0.35, 0.38, 0.40, 0.42, 0.45, 0.50):
    d = analyse(a)
    print(f"  a={a:.2f}: closed {d['Gclosed']:.4f}, {d['nclosed']:.2f} | solved {d['G']:.4f}, {d['n']:.2f} | {d['lam']:.4f} | {d['period']:.1f} | {d['b']:.4f}  (ier {d['ier']})")
# critical a by bisection
lo, hi = 0.25, 0.45
for _ in range(40):
    mid = 0.5 * (lo + hi)
    if analyse(mid)['lam'] < 1: lo = mid
    else: hi = mid
print(f"critical grazing rate (|eigenvalue| = 1): a = {lo:.4f}; G* there {0.125/lo:.4f}")
print("\nsensitivity of stability to the birth threshold (E0 = B/2), restrainers a=0.25 and over-grazers a=0.45:")
for Bj in (4, 6, 8, 10, 12, 16, 20):
    dC = analyse(0.25, Bj=Bj, E0j=Bj // 2); dD = analyse(0.45, Bj=Bj, E0j=Bj // 2)
    print(f"  B={Bj*0.25:.2f}: restrainers |lam| {dC['lam']:.4f} (b {dC['b']:.4f}); over-grazers |lam| {dD['lam']:.4f} (b {dD['b']:.4f})")
print("\nsensitivity to the PPG split E0 = 5/12 B (B=3.0, E0=1.25) and (B=2.5,E0=1.0):")
for Bj, E0j in ((12, 5), (10, 4), (10, 5), (10, 6)):
    dC = analyse(0.25, Bj=Bj, E0j=E0j); dD = analyse(0.45, Bj=Bj, E0j=E0j)
    print(f"  B={Bj*0.25:.2f}, E0={E0j*0.25:.2f}: restrainers |lam| {dC['lam']:.4f} (b {dC['b']:.4f}); over-grazers |lam| {dD['lam']:.4f} (b {dD['b']:.4f})")
print("\nsensitivity to meal size q (q=0.5: two half meals would need pi<=1 -> pi = 4 a G <= 1 only for G<=0.55 at a=0.45; shown for the fixed point only):")
for q in (2, 4, 8):
    try:
        dC = analyse(0.25, q=q); dD = analyse(0.45, q=q)
        print(f"  q={q*0.25:.2f}: restrainers |lam| {dC['lam']:.4f} (b {dC['b']:.4f}); over-grazers |lam| {dD['lam']:.4f} (b {dD['b']:.4f})")
    except Exception as ex:
        print("  q", q, "failed", ex)
