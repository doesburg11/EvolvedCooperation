"""Rung 6d theory screen (no simulation), 2026-11-29: births cost energy, on rung 6c (energy store, lam = 0.5).

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6d_birth_cost.theory

Change from rung 6c: a parent pays kappa energy per offspring, deducted from the energy it carries (if it survives):
carried = Erep - kappa * births. Mean field (type-conditioned as before): expected births per type-i individual
b_i = R * f_i / f_bar (R = 0.5 replaced, f = 1 + s * E); E_i = pi_i + m_i * lam * (E_prev_i - kappa * b_prev_i).
kappa = 0 is rung 6c. Same limits as before: a deterministic closure; no pass-rate forecast.
"""

from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5a import theory as t5
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import theory as t6b

R, LAM = 0.5, 0.5
KAPPAS = (0.0, 0.5, 1.0, 2.0)


def run(x0, mu, gens, kappa, shuffled=False, g_end=1000, win_len=1000):
    x = tuple(x0)
    x_prev = x
    gl = [1.0, 1.0, 1.0]
    E_prev = [0.0, 0.0, 0.0]
    b_prev = [0.0, 0.0, 0.0]
    win, at, fmin = [], None, 1e9
    for gen in range(1, gens + 1):
        mi = [min(1.0, (1 - R) * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]
        mv = [min(1.0, (1 - R) ** 2 * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]
        start = [w * v + (1 - w) for w, v in zip(mv, gl)]
        gs, gl = t6b.records_mem(x, start, shuffled)
        pis = t6b.payoffs(x, gs, shuffled)
        E = [pi + m * LAM * (ep - kappa * bp) for pi, m, ep, bp in zip(pis, mi, E_prev, b_prev)]
        f = [1 + t5.S * e for e in E]
        fmin = min(fmin, min(f))
        tot = sum(xi * fi for xi, fi in zip(x, f))
        b_now = [R * fi / tot for fi in f]                    # expected offspring per individual of each type
        y = [xi * fi / tot for xi, fi in zip(x, f)]
        y = [(1 - mu) * y[i] + mu / 2 * (1 - y[i]) for i in range(3)]
        x_prev = x
        x = tuple((1 - R) * xi + R * yi for xi, yi in zip(x, y))
        E_prev, b_prev = E, b_now
        if gen == g_end:
            at = x[0] + x[1]
        if gen > gens - win_len:
            win.append(x[0] + x[1])
    return at, sum(win) / len(win), x, E, fmin


def screen(kappa):
    out = [kappa]
    for mu in (0.001, 0.004):
        out.append((mu,) + run((0.1, 0.8, 0.1), mu, 4000, kappa))
    out.append(run((0.1, 0.8, 0.1), 0.001, 4000, kappa, shuffled=True)[1])
    return out


def check():
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6c_energy import theory as t6c
    a = run((0.1, 0.8, 0.1), 0.001, 60, 0.0, g_end=30, win_len=10)
    b = t6c.run((0.1, 0.8, 0.1), 0.001, 60, LAM, g_end=30, win_len=10)
    assert abs(a[0] - b[0]) < 1e-12 and abs(a[1] - b[1]) < 1e-12


def main():
    check()
    print("check: kappa = 0 reproduces the rung 6c screen (lam 0.5)")
    with ProcessPoolExecutor(len(KAPPAS)) as ex:
        rows = list(ex.map(screen, KAPPAS))
    print("| Birth cost kappa | mu | Cooperators gen 1,000 / gens 3,001-4,000 | Final ALLC / DISC / ALLD |"
          " Mean energy ALLC / DISC / ALLD | Min mean weight |")
    print("| --- | --- | --- | --- | --- | --- |")
    for row in rows:
        kappa = row[0]
        for mu, a, w, x, E, fmin in row[1:3]:
            print(f"| {kappa:.1f} | {mu} | {a:.3f} / {w:.3f} | {x[0]:.3f} / {x[1]:.3f} / {x[2]:.3f} |"
                  f" {E[0]:.2f} / {E[1]:.2f} / {E[2]:.2f} | {fmin:.3f} |")
        print(f"| {kappa:.1f} | shuffled, 0.001 | late {row[3]:.3f} | | | |")


if __name__ == "__main__":
    main()
