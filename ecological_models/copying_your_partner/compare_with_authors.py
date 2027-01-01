"""One generation in the authors' lattice script against ours, from the same layout.

The authors' script is not in this repository (licence CC BY-SA 4.0; github.com/yoavram-lab/CulturalCooperation).
Download it yourself and give its path; only its function definitions are used:

python -m ecological_models.copying_your_partner.compare_with_authors <path to their simulation script>
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from .model import one_generation

N, REPEATS = 20, 2000
SETTINGS = [(k, local) for k in ((1.3, .1, .4, .4), (1.3, .02, .4, .435), (1.3, .4, .5, .1), (3., .9, .2, .8))
            for local in (False, True)]


def one(args):
    path, s = args
    (b, c, TA, TB), local = SETTINGS[s]
    ns = {}
    exec(Path(path).read_text().split('#%% parameters')[0], ns)   # functions only, not their run
    par = dict(N=N, K=1, c=c, b=b, Ta=TA, Tb=TB, nei=1, InterProb=.5, normalizeByNumInteractions=1)
    rng = np.random.default_rng(500 + s)
    # a patchy layout, so that neighbours matter: left part mostly cooperators, right part mostly defectors
    start = (rng.random((N, N)) < np.where(np.arange(N) < N // 2, .8, .2)).astype(np.int8)
    np.random.seed(71_000 + s)
    theirs = []
    for _ in range(REPEATS):
        grid = start.copy()
        w = ns['interactions'](grid, par)
        new = ns['selection_prop' if local else 'selection_allpop'](grid, w, par)
        theirs.append((grid.mean(), w.mean(), new.mean()))
    ours = [one_generation(81_000_000 + 10_000 * s + r, start.ravel(), N, b, c, TA, TB, local) for r in range(REPEATS)]
    x, y = np.array(theirs), np.array(ours)
    z = (x.mean(0) - y.mean(0)) / np.sqrt(x.var(0) / REPEATS + y.var(0) / REPEATS)
    return dict(b=b, c=c, TA=TA, TB=TB, local=local, theirs=x.mean(0).tolist(), ours=y.mean(0).tolist(),
                sd_ratio=(x.std(0) / y.std(0)).tolist(), z=z.tolist())


if __name__ == '__main__':
    with ProcessPoolExecutor(len(SETTINGS)) as ex:
        rows = list(ex.map(one, [(sys.argv[1], s) for s in range(len(SETTINGS))]))
    res = dict(measures=['cooperators after copying', 'mean fitness', 'cooperators next generation'], repeats=REPEATS,
               largest_z=max(abs(v) for r in rows for v in r['z']), rows=rows)
    (Path(__file__).parent / 'data' / 'authors_script.json').write_text(json.dumps(res, indent=1))
    print('largest |z|', res['largest_z'], 'sd ratios', np.round([r['sd_ratio'] for r in rows], 2).tolist())
