"""Rung 6c theory screen (no simulation), 2026-11-29: an energy store on rung 6b (memory on, r = 0.5, p = 0.75).

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6c_energy.theory

Change from rung 6b: each individual's energy at reproduction is its payoff this generation (net / k) plus lam times
its energy at the previous reproduction if it is a survivor; newborns start with zero. Reproduction weights are
1 + s * energy (rung 6b: 1 + s * payoff). Survival stays random. Mean field (type-conditioned, as the rung 6b screen):
type i's mean energy E_i = pi_i + m_i * lam * E_prev_i, with m_i = (1 - r) x_prev_i / x_i the survivor share of type i.
lam = 0 is rung 6b. Same limits as before: a deterministic closure that ranks settings; no pass-rate forecast.
"""

from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5a import theory as t5
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import theory as t6b

R = 0.5
LAMS = (0.0, 0.5, 1.0)


def run(x0, mu, gens, lam, shuffled=False, g_end=1000, win_len=1000):
    x = tuple(x0)
    x_prev = x
    gl = [1.0, 1.0, 1.0]
    E_prev = [0.0, 0.0, 0.0]
    win, at, fmin = [], None, 1e9
    for gen in range(1, gens + 1):
        mi = [min(1.0, (1 - R) * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]      # survivor share
        mv = [min(1.0, (1 - R) ** 2 * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]  # carried views
        start = [w * v + (1 - w) for w, v in zip(mv, gl)]
        gs, gl = t6b.records_mem(x, start, shuffled)
        pis = t6b.payoffs(x, gs, shuffled)
        E = [pi + m * lam * ep for pi, m, ep in zip(pis, mi, E_prev)]
        f = [1 + t5.S * e for e in E]
        fmin = min(fmin, min(f))
        tot = sum(xi * fi for xi, fi in zip(x, f))
        y = [xi * fi / tot for xi, fi in zip(x, f)]
        y = [(1 - mu) * y[i] + mu / 2 * (1 - y[i]) for i in range(3)]
        x_prev = x
        x = tuple((1 - R) * xi + R * yi for xi, yi in zip(x, y))
        E_prev = E
        if gen == g_end:
            at = x[0] + x[1]
        if gen > gens - win_len:
            win.append(x[0] + x[1])
    return at, sum(win) / len(win), x, E, fmin


def screen(lam):
    out = [lam]
    for mu in (0.001, 0.004, 0.008):
        a, w, x, E, fmin = run((0.1, 0.8, 0.1), mu, 4000, lam)
        out.append((mu, a, w, x, E, fmin))
    _, ws, _, _, _ = run((0.1, 0.8, 0.1), 0.001, 4000, lam, shuffled=True)
    out.append(ws)
    return out


def check():
    # lam = 0 reproduces the rung 6b screen with memory on
    a = run((0.1, 0.8, 0.1), 0.001, 60, 0.0, g_end=30, win_len=10)
    b = t6b.run((0.1, 0.8, 0.1), 0.001, 60, 1.0, g_end=30, win_len=10)
    assert abs(a[0] - b[0]) < 1e-12 and abs(a[1] - b[1]) < 1e-12


def main():
    check()
    print("check: lam = 0 reproduces the rung 6b (memory on) screen")
    with ProcessPoolExecutor(len(LAMS)) as ex:
        rows = list(ex.map(screen, LAMS))
    print("| Energy carried lam | mu | Cooperators gen 1,000 / gens 3,001-4,000 | Final ALLC / DISC / ALLD |"
          " Mean energy ALLC / DISC / ALLD | Min fitness weight |")
    print("| --- | --- | --- | --- | --- | --- |")
    for row in rows:
        lam = row[0]
        for mu, a, w, x, E, fmin in row[1:4]:
            print(f"| {lam:.1f} | {mu} | {a:.3f} / {w:.3f} | {x[0]:.3f} / {x[1]:.3f} / {x[2]:.3f} |"
                  f" {E[0]:.2f} / {E[1]:.2f} / {E[2]:.2f} | {fmin:.3f} |")
        print(f"| {lam:.1f} | shuffled, 0.001 | late {row[4]:.3f} | | | |")


if __name__ == "__main__":
    main()
