"""Rung 6b theory screen (no simulation), 2026-11-28: survivor memory on rung 6a (r = 0.5, empathy p = 0.75).

    ./.conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung6b_memory.theory

Change from rung 6a: survivors keep their views of other survivors into the next generation; every view involving a
newborn (held by or about it) starts good, as before. Mean field: a share m = (1 - r)^2 of observer-target pairs are
survivor-survivor. Type-conditioned (Codex review): of the current type-i individuals, a share (1 - r) x_prev_i /
x_cur_i are survivors (survivors keep their strategy; x_prev before replacement), and a share (1 - r) of observers are
survivors, so m_i = (1 - r)^2 x_prev_i / x_cur_i (capped at 1) and type i's good-view share at the start of a
generation is m_i * g_end_i(previous) + (1 - m_i), with m passed as the on/off switch (0 or 1). Otherwise rung 5c's mixed record dynamics (rung5c_partial_empathy/theory.py) and rung 6a's partial
replacement. m = 0 is rung 6a. Same limits as before: ranks settings within the mean field, no pass-rate forecast.
"""

from concurrent.futures import ProcessPoolExecutor

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5a import theory as t5

P, R = 0.75, 0.5


def records_mem(x, g_start, shuffled=False, p=P, q=t5.Q, o=t5.O, e=t5.E, a=t5.A, k=t5.K, steps=t5.STEPS):
    """rung5c records_mix with a given start; returns (time-averaged g, end-of-generation g)."""
    xc, xd, xa = x
    g = list(g_start)
    acc = [0.0, 0.0, 0.0]
    du = 1.0 / steps
    for _ in range(k):
        g0 = list(g)
        for _ in range(steps):
            good_mass = xc * g[0] + xd * g[1] + xa * g[2]
            bbar = 1.0 - good_mass
            pc = 1 - e * good_mass
            pa = 1 - good_mass
            if shuffled:
                h_i = (1 - q) + q * (1 - bbar)
                pd = 1 - good_mass * (e * h_i + q * bbar)
            else:
                pd_own = 1 - sum(xy * gy * (e * ((1 - q) + q * gy) + q * (1 - gy)) for xy, gy in zip(x, g))
                pd = p * (1 - e * good_mass) + (1 - p) * pd_own
            ps = [(1 - a) * v + a * (1 - v) for v in (pc, pd, pa)]
            for i in range(3):
                g[i] += o * (ps[i] - g0[i]) * du
                acc[i] += g[i] * du
    return [v / k for v in acc], g


def payoffs(x, gs, shuffled=False):
    bbar = sum(xi * (1 - gi) for xi, gi in zip(x, gs))
    hc = [(1 - t5.E)] * 3
    hd = [(1 - t5.E) * ((1 - t5.Q) + t5.Q * (1 - bbar))] * 3 if shuffled else \
        [(1 - t5.E) * ((1 - t5.Q) + t5.Q * gy) for gy in gs]
    h = (hc, hd, [0.0] * 3)
    return [t5.B * sum(x[d] * h[d][me] for d in range(3)) - t5.C * sum(x[r] * h[me][r] for r in range(3))
            for me in range(3)]


def run(x0, mu, gens, m, shuffled=False, g_end=None, win_len=None):
    x = tuple(x0)
    x_prev = x
    gl = [1.0, 1.0, 1.0]
    win, at = [], None
    for gen in range(1, gens + 1):
        mi = [m * min(1.0, (1 - R) ** 2 * xp / xc) if xc > 0 else 0.0 for xp, xc in zip(x_prev, x)]
        start = [w * v + (1 - w) for w, v in zip(mi, gl)]
        x_prev = x
        gs, gl = records_mem(x, start, shuffled)
        pis = payoffs(x, gs, shuffled)
        f = [1 + t5.S * pi for pi in pis]
        tot = sum(xi * fi for xi, fi in zip(x, f))
        y = [xi * fi / tot for xi, fi in zip(x, f)]
        y = [(1 - mu) * y[i] + mu / 2 * (1 - y[i]) for i in range(3)]
        x = tuple((1 - R) * xi + R * yi for xi, yi in zip(x, y))
        if gen == g_end:
            at = x[0] + x[1]
        if gen > gens - win_len:
            win.append(x[0] + x[1])
    return at, sum(win) / len(win), x, gl


def screen(m):
    gens, ge, wl = 4000, 1000, 1000
    a, w, x, gl = run((0.1, 0.8, 0.1), 0.001, gens, m, g_end=ge, win_len=wl)
    _, ws, _, _ = run((0.1, 0.8, 0.1), 0.001, gens, m, shuffled=True, g_end=ge, win_len=wl)
    a2, w2, x2, _ = run((0.1, 0.8, 0.1), 0.004, gens, m, g_end=ge, win_len=wl)
    _, w8, x8, _ = run((0.1, 0.8, 0.1), 0.004, 8000, m, g_end=ge, win_len=wl)
    return m, a, w, x, ws, gl, w2, x2, w8, x8


def check():
    # m = 0 must equal rung 5c's mixed records from an all-good start (the rung 6a screen's dynamics)
    from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung5c_partial_empathy import theory as t5c
    x = (0.1, 0.8, 0.1)
    a = t5c.records_mix(x, P)
    b, _ = records_mem(x, [1.0, 1.0, 1.0])
    assert max(abs(u - v) for u, v in zip(a, b)) < 1e-12


def main():
    check()
    print("check: m = 0 start reproduces rung 5c's mixed records (p 0.75)")
    with ProcessPoolExecutor(2) as ex:
        rows = list(ex.map(screen, (0.0, 1.0)))
    print("| Survivor memory (0 off, 1 on) | Cooperators gen 1,000 / gens 3,001-4,000 (mu 0.001) |"
          " Final ALLC / DISC / ALLD | Shuffled | End-of-generation good views ALLC / DISC / ALLD |"
          " Same at mu 0.004: cooperators late; final ALLC / DISC / ALLD | mu 0.004 over 8,000 generations |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for m, a, w, x, ws, gl, w2, x2, w8, x8 in rows:
        print(f"| {m:.2f} | {a:.3f} / {w:.3f} | {x[0]:.3f} / {x[1]:.3f} / {x[2]:.3f} | {ws:.3f} |"
              f" {gl[0]:.3f} / {gl[1]:.3f} / {gl[2]:.3f} | {w2:.3f}; {x2[0]:.3f} / {x2[1]:.3f} / {x2[2]:.3f} |"
              f" {w8:.3f}; {x8[0]:.3f} / {x8[1]:.3f} / {x8[2]:.3f} |")


if __name__ == "__main__":
    main()
