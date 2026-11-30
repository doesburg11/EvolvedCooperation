"""Rung 7 theory screen (no simulation), 2026-11-30: food from the environment on rung 6d2's energy store.

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung7_food.theory

Change (proposal): besides the social payoff, each individual gets food income each generation from a fixed total
F shared among the N individuals, mean f = F / N per individual. Energy at reproduction E = pi + f + m * lam * E_prev.
Mean field (rung 6c screen, lam 0.5): only the mean f enters; the budget rule of rung 6d2 is not represented.
f = 0 is the rung 6c screen.
"""

from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5a import theory as t5
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory import theory as t6b
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6c_energy import theory as t6c

R, LAM = 0.5, 0.5
FOODS = (0.0, 0.5, 1.0, 2.0, 4.0, 8.0)


def run(x0, mu, gens, food, shuffled=False, g_end=1000, win_len=1000):
    x = tuple(x0)
    x_prev = x
    gl = [1.0, 1.0, 1.0]
    E_prev = [0.0, 0.0, 0.0]
    win, at = [], None
    for gen in range(1, gens + 1):
        mi = [min(1.0, (1 - R) * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]
        mv = [min(1.0, (1 - R) ** 2 * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]
        start = [w * v + (1 - w) for w, v in zip(mv, gl)]
        gs, gl = t6b.records_mem(x, start, shuffled)
        pis = t6b.payoffs(x, gs, shuffled)
        E = [pi + food + m * LAM * ep for pi, m, ep in zip(pis, mi, E_prev)]
        f = [1 + t5.S * e for e in E]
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
    return at, sum(win) / len(win), x, E


def screen(food):
    out = [food]
    for mu in (0.001, 0.004):
        out.append((mu,) + run((0.1, 0.8, 0.1), mu, 4000, food))
    out.append(run((0.1, 0.8, 0.1), 0.001, 4000, food, shuffled=True)[1])
    return out


def main():
    a = run((0.1, 0.8, 0.1), 0.001, 60, 0.0, g_end=30, win_len=10)
    b = t6c.run((0.1, 0.8, 0.1), 0.001, 60, LAM, g_end=30, win_len=10)
    assert abs(a[0] - b[0]) < 1e-12 and abs(a[1] - b[1]) < 1e-12
    print("check: food 0 reproduces the rung 6c screen (lam 0.5)")
    with ProcessPoolExecutor(len(FOODS)) as ex:
        rows = list(ex.map(screen, FOODS))
    print("| Food per individual f | mu | Cooperators gen 1,000 / gens 3,001-4,000 | Final ALLC / DISC / ALLD |"
          " Mean energy ALLC / DISC / ALLD | Shuffled late (mu 0.001) |")
    print("| --- | --- | --- | --- | --- | --- |")
    for food, *rest, ws in rows:
        for mu, a, w, x, E in rest:
            print(f"| {food:.1f} | {mu} | {a:.3f} / {w:.3f} | {x[0]:.3f} / {x[1]:.3f} / {x[2]:.3f} |"
                  f" {E[0]:.2f} / {E[1]:.2f} / {E[2]:.2f} | {ws:.3f} |")


if __name__ == "__main__":
    main()
