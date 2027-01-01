"""Registered checks of the rebuild (PREREG.md).

python -m ecological_models.copying_your_partner.run equations
python -m ecological_models.copying_your_partner.run lattice [--workers 28]
python -m ecological_models.copying_your_partner.run verdict
"""
import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from . import model as m

DATA = Path(__file__).parent / 'data'
GENERATIONS, REPEATS, SIDE, B = 10_000, 50, 100, 1.3
# the grids of the authors' heat maps (Fig. 4a, 4b, S2), read from the cell edges in their figure files
MAPS = {
    'fig4a_global': dict(local=False, x=np.round(np.arange(26) * 0.02, 2), c=np.round(np.arange(21) * 0.01, 2)),
    'fig4b_global': dict(local=False, x=np.round(np.arange(-10, 11) * 0.01, 2), c=np.round(np.arange(26) * 0.02, 2)),
    'figS2_local': dict(local=True, x=np.round(np.arange(26) * 0.02, 2), c=np.round(np.arange(21) * 0.01, 2)),
}


def rates(name, x):
    """(T_A, T_B) at a grid column: T_A = T_B = x, or T_A = 0.4 and x = T_A - T_B."""
    return (0.4, 0.4 - x) if name == 'fig4b_global' else (x, x)


# ---------- equations ----------

def draw(rng):
    TA, TB, alpha, v = rng.uniform(0.02, 0.98, 4)
    b = rng.uniform(0.1, 10)
    return b, rng.uniform(0, min(b, 1)), TA, TB, alpha, v


def check_regimes(n=100_000, margin=0.005, seed=1):
    rng, used, wrong, roots, count = np.random.default_rng(seed), 0, 0, 0, dict.fromkeys('CDPU', 0)
    left_out = other = 0    # errors of the rule as printed: in the case the text leaves out, and elsewhere
    grid = np.linspace(0.001, 0.999, 999)
    while used < n:
        k = draw(rng)
        b, c, TA, TB, alpha, v = k
        if (abs(TA - TB) < margin or abs(c - m.gamma1(b, TA, TB, alpha, v)) < margin
                or abs(c - m.gamma2(b, TA, TB, alpha, v)) < margin or abs(v - m.v_hat(TA, TB)) < margin):
            continue
        used += 1
        r = m.regime(*k)
        count[r] += 1
        seen = m.regime_from_recursion(*k)
        wrong += r != seen
        if m.regime(*k, printed=True) != seen:
            case = TA < TB and v < m.v_hat(TA, TB) and m.gamma2(b, TA, TB, alpha, v) < c < m.gamma1(b, TA, TB, alpha, v)
            left_out, other = left_out + case, other + (not case)
        if r in 'PU':
            p = m.p_star(*k)
            roots += not (0 < p < 1 and abs(m.step(p, *k) - p) < 1e-10)
        else:
            d = m.step(grid, *k) - grid
            roots += not (np.all(d > 0) if r == 'C' else np.all(d < 0))
    return dict(sets=used, regimes=count, regime_wrong=int(wrong), equilibrium_wrong=int(roots),
                printed_wrong_in_left_out_case=int(left_out), printed_wrong_elsewhere=int(other))


def check_named():
    """The two curves of Fig. 3d."""
    return dict(
        fig3d_orange=[m.regime_from_recursion(12, .35, .4, .9, .45, 1.0), m.p_star(12, .35, .4, .9, .45, 1.0)],
        fig3d_blue=[m.regime_from_recursion(1.3, .904, .5, .1, .4, 1.0), m.p_star(1.3, .904, .5, .1, .4, 1.0)])


def check_a1(n=2_000, seed=2):
    """At alpha = a1 a rare defector among cooperators should be exactly neutral. Which printed form does that?"""
    rng, worst = np.random.default_rng(seed), {-1: 0.0, 1: 0.0}
    for _ in range(n):
        b, c, TA, TB, _, v = draw(rng)
        for s in worst:
            al = m.a1(b, c, TA, TB, v, s)
            e = 1e-6
            growth = (1 - m.step(1 - e, b, c, TA, TB, al, v)) / e
            worst[s] = max(worst[s], abs(growth - 1) / (1 + abs(al) * b))
    return {'1+b-c': worst[-1], '1+b+c': worst[1]}


def check_modifier(n=5_000, seed=3, follow=200, generations=50_000):
    rng, used, wrong, res = np.random.default_rng(seed), 0, 0, []
    while used < n:
        b, c, TA, TB, al1, _ = draw(rng)
        al2 = rng.uniform()
        if (m.regime(b, c, TA, TB, al1, 1.0) != 'P' or abs(al2 - al1) < 0.01
                or not 0.01 < m.p_star(b, c, TA, TB, al1, 1.0) < 0.99):
            continue
        used += 1
        g = m.modifier_growth(b, c, TA, TB, al1, al2)
        wrong += (g > 1) != (al2 < al1)
        if al2 < al1 and len(res) < follow:
            p = m.p_star(b, c, TA, TB, al1, 1.0)
            x = np.array([p * .99, (1 - p) * .99, p * .01, (1 - p) * .01])
            for _ in range(generations):
                x = m.modifier_step(x, b, c, TA, TB, al1, al2)
            res.append([p, x[0] + x[2], x[2] + x[3]])
    res = np.array(res)
    return dict(sets=used, wrong=int(wrong), followed=len(res), modifier_rose=int((res[:, 2] > .01).sum()),
                cooperation_fell=int((res[:, 1] < res[:, 0]).sum()),
                cooperation_gone=int((res[:, 1] < 1e-3).sum()), mean_start=res[:, 0].mean(), mean_end=res[:, 1].mean())


# ---------- lattice ----------

def cell(job):
    k, name, j, i = job
    spec = MAPS[name]
    TA, TB = rates(name, float(spec['x'][i]))
    out = []
    for r in range(REPEATS):
        f = m.lattice_run(1_000_000 * k + 1_000 * (j * len(spec['x']) + i) + r, SIDE, B, float(spec['c'][j]), TA, TB,
                          GENERATIONS, spec['local'], 0.5)
        out.append((f[-1], len(f) - 1))
    return name, j, i, out


def lattice(workers):
    jobs = [(k, n, j, i) for k, (n, s) in enumerate(MAPS.items(), 1)
            for j in range(len(s['c'])) for i in range(len(s['x']))]
    # cells next to the switch run longest: shuffled, so that the load spreads
    np.random.default_rng(0).shuffle(jobs)
    jobs = [(int(a), str(b), int(c), int(d)) for a, b, c, d in jobs]
    final = {n: np.zeros((len(s['c']), len(s['x']), REPEATS)) for n, s in MAPS.items()}
    gens = {n: np.zeros_like(a, dtype=np.int32) for n, a in final.items()}
    with ProcessPoolExecutor(workers) as ex:
        for n, j, i, out in ex.map(cell, jobs, chunksize=4):
            final[n][j, i], gens[n][j, i] = zip(*out)
    np.savez_compressed(DATA / 'lattice.npz', **{f'{n}_final': a.astype(np.float32) for n, a in final.items()},
                        **{f'{n}_gens': a for n, a in gens.items()})


def point(r):
    f = m.lattice_run(50_000_000 + r, SIDE, B, 0.02, 0.4, 0.435, GENERATIONS, False, 0.5)
    return f[::10].tolist(), float(f[-1]), len(f) - 1


def series(workers):
    with ProcessPoolExecutor(workers) as ex:
        out = list(ex.map(point, range(50)))
    (DATA / 'fig4c.json').write_text(json.dumps(dict(
        every=10, first_runs=[np.round(o[0], 4).tolist() for o in out[:5]], final=[o[1] for o in out],
        generations=[o[2] for o in out])))


# ---------- verdict ----------

def switch(col, c):
    """Cost at which cooperation falls through one half (linear between grid costs); None if it does not."""
    below = np.where(col < 0.5)[0]
    if len(below) == 0 or below[0] == 0:
        return None
    j = below[0]
    return float(c[j - 1] + (c[j] - c[j - 1]) * (col[j - 1] - .5) / (col[j - 1] - col[j]))


def verdict():
    eq = json.loads((DATA / 'equations.json').read_text())
    theirs = json.loads((DATA / 'authors_maps.json').read_text())
    z, out = np.load(DATA / 'lattice.npz'), {}
    for n, s in MAPS.items():
        ours, his = z[f'{n}_final'].mean(2), np.array(theirs[n])
        sw = [(switch(ours[:, i], s['c']), switch(his[:, i], s['c'])) for i in range(len(s['x']))]
        sw_any = [a for a in sw if a != (None, None)]       # a column where only one map switches counts as a miss
        both = np.array([a for a in sw_any if None not in a]).reshape(-1, 2)
        gap = np.abs(both[:, 0] - both[:, 1])
        step = s['c'][1] - s['c'][0]
        theory = []
        for x, (a, _) in zip(s['x'], sw):
            TA, TB = rates(n, x)
            theory.append(None if a is None else a - m.gamma1(B, TA, TB, 1 / 8, 1.0))
        out[n] = dict(cells=ours.size, within_025=float((np.abs(ours - his) <= .25).mean()),
                      largest_gap=float(np.abs(ours - his).max()), columns=len(sw_any), only_one_switches=len(sw_any) - len(both),
                      switch_within_one_step=float((gap <= step + 1e-9).sum() / max(len(sw_any), 1)),
                      switch_gap_max=float(gap.max()) if len(gap) else None,
                      switch=sw, switch_minus_gamma1=theory,
                      unresolved=int((z[f'{n}_gens'] == GENERATIONS).sum()))
        out[n]['passed'] = bool(out[n]['within_025'] >= .95 and out[n]['switch_within_one_step'] >= .9)
    f = json.loads((DATA / 'fig4c.json').read_text())
    mixed = sum(0 < a < 1 for a in f['final'])
    cmp_ = json.loads((DATA / 'authors_script.json').read_text())
    r, mo = eq['regimes'], eq['modifier']
    res = dict(
        R1=bool(r['regime_wrong'] == 0 and r['equilibrium_wrong'] == r['printed_wrong_elsewhere'] == 0 and eq['named']['fig3d_orange'][0] == 'P'
                and eq['named']['fig3d_blue'][0] == 'U'),
        R2=bool(mo['wrong'] == 0 and mo['modifier_rose'] == mo['followed'] == mo['cooperation_fell']),
        R3=bool(all(o['passed'] for o in out.values())), R4=bool(mixed >= 40),
        R5=bool(cmp_['largest_z'] < 4), fig4c_mixed=mixed, maps=out)
    res['rebuild_passed'] = all(res[k] for k in ('R1', 'R2', 'R3', 'R4', 'R5'))
    (DATA / 'verdict.json').write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != 'maps'}, indent=1))
    for n, o in out.items():
        print(n, {k: v for k, v in o.items() if k not in ('switch', 'switch_minus_gamma1')})


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('part', choices=['equations', 'lattice', 'verdict'])
    ap.add_argument('--workers', type=int, default=28)
    a = ap.parse_args()
    DATA.mkdir(exist_ok=True)
    if a.part == 'equations':
        res = dict(regimes=check_regimes(), named=check_named(), a1_error=check_a1(), modifier=check_modifier())
        (DATA / 'equations.json').write_text(json.dumps(res, indent=1))
        print(json.dumps(res, indent=1))
    elif a.part == 'lattice':
        series(a.workers)
        lattice(a.workers)
    else:
        verdict()
