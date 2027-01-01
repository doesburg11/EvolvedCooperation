"""The registered run (PREREG.md).

python -m ecological_models.evolving_willingness_to_copy.run --out <folder> [--workers 28] [--scale 1]
"""
import argparse
import json
import subprocess
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from scipy.stats import beta, fisher_exact

from .model import ANYONE, C, D, H, LEVELS, MARK_C, MARK_D, NEIGHBOUR, PARTNER, final_state, invade, long_run

HERE = Path(__file__).parent
B, COST, T, MU = 1.3, 0.03, 0.8, 0.001
GENERATIONS, WINDOW, LATE = 40_000, 500, 20_000
HOLD = 0.75                         # help withheld at most half of what it is without selection (0.5)
MARKS, CAP, CHUNK = np.array([20, 200, 1000]), 50_000, 50

# long runs: name -> (side, benefit, cost, who is copied, births local, start type, start level, willingness mutates)
LONG = {
    'M': (100, B, COST, PARTNER, True, D, 0, True),
    'A': (100, B, COST, ANYONE, True, D, 0, True),
    'Z': (100, 0., 0., PARTNER, True, D, 0, True),
    'F0': (100, B, COST, PARTNER, True, D, 0, False),
    'N': (100, B, COST, NEIGHBOUR, True, D, 0, True),
    'G': (100, B, COST, PARTNER, False, D, 0, True),
    'M_from_C': (100, B, COST, PARTNER, True, C, 4, True),
    'A_from_C': (100, B, COST, ANYONE, True, C, 4, True),
    'M_c05': (100, B, .05, PARTNER, True, D, 0, True),
    'M_c10': (100, B, .10, PARTNER, True, D, 0, True),
    'M_side50': (50, B, COST, PARTNER, True, D, 0, True),
}
REPEATS = 60
# trials: name -> (residents, who is copied, newcomer, its level, number)
TRIALS = {
    'arise_M_C': ('D', PARTNER, C, -1, 20_000), 'arise_M_mark': ('D', PARTNER, MARK_D, -1, 50_000),
    'arise_A_C': ('D', ANYONE, C, -1, 50_000), 'arise_A_mark': ('D', ANYONE, MARK_D, -1, 50_000),
}
for _arm, _who, _n in (('M', PARTNER, 100_000), ('A', ANYONE, 20_000)):
    for _name, _type, _lev in (('D0', D, 0), ('D1', D, 4), ('H0', H, 0), ('mark0', MARK_C, 0), ('mark1', MARK_C, 4)):
        TRIALS[f'last_{_arm}_{_name}'] = ('C', _who, _type, _lev, 200_000 if (_arm, _name) == ('M', 'H0') else _n)
RESIDENTS = 20


def long_job(a):
    name, r, seed0, gens = a
    side, b, c, who, local, t0, w0, mut = LONG[name]
    k = list(LONG).index(name)
    return name, r, long_run(seed0 + 1_000 * k + r, side, b, c, T, who, local, MU, MU if mut else 0., t0, w0,
                             gens, WINDOW)


def resident_job(a):
    """A settled world of the tested mechanism; everybody is made a full helper, willingness stays as evolved."""
    r, seed0, gens = a
    t, w = final_state(seed0 + 900_000 + r, 50, B, COST, T, PARTNER, True, MU, MU, D, 0, gens)
    rng = np.random.default_rng(seed0 + 910_000 + r)
    return float((t == C).mean()), np.full(t.size, C, np.int8), w, rng.integers(0, LEVELS, t.size).astype(np.int8)


def trial_job(a):
    name, chunk, seed0, t, w = a
    _, who, founder, level, _ = TRIALS[name]
    k = list(TRIALS).index(name)
    return name, chunk % RESIDENTS, invade(seed0 + 10_000_000 + 100_000 * k + chunk, 50, B, COST, T, who, True, t, w,
                                           founder, level, CHUNK, CAP, MARKS)


def bounds(x, n):
    """Two-sided exact 95% interval of a share."""
    return [float(beta.ppf(.025, x, n - x + 1)) if x else 0., float(beta.ppf(.975, x + 1, n - x)) if x < n else 1.]


def growth(out, res, rng, mark, draws=10_000):
    """Mean carriers after MARKS[mark] generations, 95% interval: resampled over resident populations, then over jobs."""
    m = out[:, :, mark].mean(1)
    groups = [m[res == r] for r in np.unique(res)]
    g = np.empty(draws)
    for i in range(draws):
        pick = rng.integers(0, len(groups), len(groups))
        g[i] = np.mean([groups[p][rng.integers(0, len(groups[p]), len(groups[p]))].mean() for p in pick])
    return [float(m.mean()), *np.quantile(g, [.025, .975]).tolist()]


def more(x, n, y, m):
    """One-sided exact test (Fisher) that the first share is larger."""
    return float(fisher_exact([[int(x), int(n - x)], [int(y), int(m - y)]], 'greater')[1])


def share_interval(f, res, rng, draws=10_000):
    """Takeover share: the wider of the exact interval and one resampled over the resident worlds."""
    won, n = f == 1, f.size
    lo, hi = bounds(int(won.sum()), n)
    worlds = np.array([won[res == r].mean() for r in np.unique(res)])
    q = np.quantile(worlds[rng.integers(0, len(worlds), (draws, len(worlds)))].mean(1), [.025, .975])
    return [float(min(lo, q[0])), float(max(hi, q[1]))]


def summarise(longs, trials):
    late = LATE // WINDOW
    arms = {}
    for n, a in longs.items():
        h = a[:, -late:, 0]
        arms[n] = dict(holds=int((h.min(1) >= HOLD).sum()), runs=len(a), help=float(h.mean()),
                       help_runs=[float(v) for v in np.quantile(h.mean(1), [0, .5, 1])], full_cheaters=float(a[:, -late:, 1].mean()),
                       willingness=float(a[:, -late:, 2].mean()),
                       willingness_sd=float(a[:, -late:, 2].mean(1).std()), never_copy=float(a[:, -late:, 3].mean()))
    rng, tr = np.random.default_rng(0), {}
    for n, (out, res) in trials.items():
        f, k = out[:, :, -1], out.shape[0] * out.shape[1]
        x = int((f == 1).sum())
        tr[n] = dict(trials=k, takeovers=x, undecided=int((f == 2).sum()), share=share_interval(f, res, rng),
                     growth200=growth(out, res, rng, 1), growth1000=growth(out, res, rng, 2), mean20=float(out[:, :, 0].mean()))
    return arms, tr


def judge(arms, tr, side=2500):
    """The criteria of PREREG.md; None = inconclusive."""
    def usable(*names):
        return all(tr[n]['undecided'] <= .01 * tr[n]['trials'] for n in names)

    def more_often(a, b, label):
        """a takes over more often than b; needs 10 takeovers of the label and few undecided trials."""
        if tr[label]['takeovers'] < 10 or not usable(a, b):
            return None
        return more(tr[a]['takeovers'], tr[a]['trials'], tr[b]['takeovers'], tr[b]['trials']) < .05

    def both(*v):
        return False if any(x is not None and not x for x in v) else (None if None in v else True)

    def share(n, k):
        return tr[n]['share'][k] if usable(n) else None

    def below(x, y):
        return None if x is None or y is None else x < y

    g = lambda n, mark='growth200': tr[n][mark]
    c = dict(
        L0=abs(arms['Z']['help'] - .5) <= .05 + 1e-12, L1=arms['M']['holds'] >= .75 * arms['M']['runs'],
        L2=arms['A']['holds'] <= .25 * arms['A']['runs'],
        A1=g('arise_M_C')[1] > max(1, g('arise_M_mark')[2]),
        A2=more_often('arise_M_C', 'arise_M_mark', 'arise_M_mark'),
        A3=both(g('arise_A_C')[2] < 1, more_often('arise_A_mark', 'arise_A_C', 'arise_A_mark')))
    for n in ('D0', 'D1', 'H0'):
        m, a = f'last_M_{n}', f'last_A_{n}'
        limit = 1 if n == 'D1' else g('last_M_mark0', 'growth1000')[1]
        c[f'B1_{n}'] = g(m, 'growth1000')[2] < limit
        c[f'B2_{n}'] = below(share(m, 1), 1 / side)
        if n != 'D1':
            c[f'B2_{n}'] = both(c[f'B2_{n}'], more_often('last_M_mark0', m, 'last_M_mark0'))
            c[f'B3_{n}'] = both(more_often(a, 'last_A_mark0', 'last_A_mark0'), below(1 / side, share(a, 0)))
    worst = [share(f'last_M_{n}', 1) for n in ('D0', 'D1', 'H0')]
    c['link'] = None if None in worst else below(max(worst), share('arise_M_C', 0))
    link_full = None if None in worst[:2] else below(max(worst[:2]), share('arise_M_C', 0))
    c = {k: None if v is None else bool(v) for k, v in c.items()}

    def level(c):
        part = {s: both(*[v for k, v in c.items() if k[0] == s]) for s in 'LAB'}
        if not c['L0']:
            return part, 'no level: reference invalid'
        if part['A'] and part['B']:
            return part, 'level 1' if part['L'] and c['link'] else 'levels 2 and 3 separately, not level 1'
        return part, 'level 2' if part['B'] else 'level 3' if part['A'] else 'no level'

    part, label = level(c)
    if label != 'level 1' and 'reference' not in label:
        full = {k: v for k, v in c.items() if not k.endswith('H0') and k != 'link'}
        if part['B'] is False and both(link_full, *full.values()):
            label = 'no level: partial test points to level 1, full cheaters only'
    return dict(criteria=c, parts=dict(long=part['L'], arises=part['A'], lasts=part['B']), level=label,
                cheating_wins_in_control=both(c['B3_D0'], c['B3_H0']))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--workers', type=int, default=28)
    ap.add_argument('--scale', type=float, default=1., help='below 1 only for pilots: fewer runs and trials, other seeds')
    a = ap.parse_args()
    out, t0 = Path(a.out), time.time()
    out.mkdir(parents=True, exist_ok=True)
    final = a.scale == 1
    if final:
        dirty = subprocess.run(['git', 'status', '--porcelain', '--', str(HERE), str(HERE.parent / 'copying_your_partner' / 'model.py')],
                               capture_output=True, text=True, check=True).stdout
        if [l for l in dirty.splitlines() if l.endswith('.py') or l.endswith('.md')]:
            raise SystemExit('uncommitted changes:\n' + dirty)
    seed0 = 100_000_000 if final else 300_000_000
    reps, gens = max(4, round(REPEATS * a.scale)), GENERATIONS
    with ProcessPoolExecutor(a.workers) as ex:
        longs = {n: [None] * reps for n in LONG}
        jobs = sorted(((n, r, seed0, gens) for n in LONG for r in range(reps)), key=lambda j: -LONG[j[0]][0])
        for n, r, o in ex.map(long_job, jobs):
            longs[n][r] = o
        longs = {n: np.array(v) for n, v in longs.items()}
        np.savez_compressed(out / 'long.npz', **longs)
        print('long runs', round(time.time() - t0), 's', flush=True)
        res = list(ex.map(resident_job, [(r, seed0, gens) for r in range(RESIDENTS)]))
        jobs = []
        for n, (kind, *_, number) in TRIALS.items():
            for chunk in range(max(RESIDENTS, round(number * a.scale / CHUNK))):
                _, tc, w_evolved, w_any = res[chunk % RESIDENTS]
                jobs.append((n, chunk, seed0, tc, w_evolved) if kind == 'C' else
                            (n, chunk, seed0, np.full(2500, D, np.int8), w_any))
        jobs = [jobs[i] for i in np.random.default_rng(0).permutation(len(jobs))]
        got = {n: ([], []) for n in TRIALS}
        for i, (n, r, o) in enumerate(ex.map(trial_job, jobs)):
            got[n][0].append(o)
            got[n][1].append(r)
            if (time.time() - t0) * a.workers > 60 * 3600:
                raise SystemExit('kill rule: 60 CPU-hours')
            if i % 500 == 0:
                print('trials', i, 'of', len(jobs), round(time.time() - t0), 's', flush=True)
    trials = {n: (np.array(o), np.array(r)) for n, (o, r) in got.items()}
    np.savez_compressed(out / 'trials.npz', **{f'{n}_{k}': v.astype(np.int16) for n, p in trials.items() for k, v in zip(('out', 'res'), p)})
    arms, tr = summarise(longs, trials)
    result = dict(scale=a.scale, seconds=round(time.time() - t0), resident_full_helpers=[r[0] for r in res], arms=arms, trials=tr,
                  verdict=judge(arms, tr))
    (out / 'result.json').write_text(json.dumps(result, indent=1))
    print(json.dumps(result['verdict'], indent=1))


if __name__ == '__main__':
    main()
