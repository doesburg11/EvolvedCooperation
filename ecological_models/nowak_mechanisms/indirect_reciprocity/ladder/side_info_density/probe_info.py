"""Information-density measurement (2026-12-02; measurement only, not registered, agreed with the user as the last
step before closing the ladder). Rung 17a2's registered model (test arm, main start, registered settings), with
play_sp patched to count, without any extra random draws: per donor decision with a recipient, whether the donor has
itself observed at least one act by that recipient EARLIER IN THE SAME STEP (a lower bound for "informed", since
views carried from earlier steps are not counted), and observers per act. Compared with the same quantities in the
PredPreyGrass port (eco_evolutionary_ir_sharing/info_density_check.py, where "informed" counts the donor's whole
lifetime, an upper bound). Seeds 0-3, 1,000 steps.
"""
import inspect
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import model as M
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung17a2_random_placement import run as R

HERE = Path(__file__).resolve().parent
SEEDS, GENS = (0, 1, 2, 3), 1000
X = M.NST   # extra stats slots: X decisions, X+1 informed decisions, X+2 observations
_ns = dict(vars(M))
_p = inspect.getsource(M.play_sp.py_func).replace("cache=True", "cache=False")
for a, b in (("    nb = np.empty(8, np.int64)\n", "    nb = np.empty(8, np.int64)\n    INF = np.zeros((n, n), np.bool_)\n"),
             ("            consulted = False\n", "            stats[X_] += 1.0\n            if INF[i, j]:\n                stats[X_ + 1] += 1.0\n            consulted = False\n"),
             ("                ob_row[1] += nobs\n", "                ob_row[1] += nobs\n                stats[X_ + 2] += nobs\n                for w in range(n):\n                    if observed[w]:\n                        INF[w, i] = True\n")):
    assert _p.count(a) == 1, a
    _p = _p.replace(a, b)
_ns["X_"] = X
exec(compile(_p, "play_sp_info", "exec"), _ns)
_g = inspect.getsource(M.generation_sp.py_func).replace("cache=True", "cache=False")
exec(compile(_g, "generation_sp_info", "exec"), _ns)
_r = inspect.getsource(M.run_sp).replace("def run_sp(", "def run_sp_info(", 1)
_old = "    stats, stats_g1 = np.zeros(NST), np.zeros(NST)\n"
assert _r.count(_old) == 1
_r = _r.replace(_old, "    stats, stats_g1 = np.zeros(NST + 3), np.zeros(NST + 3)\n")
exec(compile(_r, "run_sp_info", "exec"), _ns)


def one(seed):
    out = _ns["run_sp_info"](R.Q, R.O, R.E, R.A, 0.001, R.MAIN, R.ARMS["test"], seed, R.GRID, gens=GENS, n=R.N, k=R.K,
                             b=R.B_, c=R.C_, s=R.S_, pe=R.P_EMP, r=R.R_REP, memory=R.MEMORY, lam=R.LAM, kappa=R.KAPPA,
                             food=R.FOOD, starve=R.STARVE, theta=R.THETA, ro=R.RO, fcap=R.FCAP, share=R.SHARE,
                             forage=R.FORAGE, pdeath=R.PDEATH, catch=R.CATCH, genes=True, sigma=R.SIGMA, rand_place=True)
    st = out[2]
    return seed, int(out[10]), st[X], st[X + 1] / st[X], st[X + 2] / st[X]


def main():
    with Pool(len(SEEDS)) as p:
        res = p.map(one, SEEDS)
    L = [__doc__.strip(), "", "seed | extinct_at | decisions | informed share (same step) | observers per act"]
    L += [f"{s} | {e} | {int(d)} | {inf:.3f} | {obs:.2f}" for s, e, d, inf, obs in res]
    L += ["", f"mean informed share {np.mean([r[3] for r in res]):.3f}; mean observers per act {np.mean([r[4] for r in res]):.2f}"]
    txt = "\n".join(L) + "\n"
    (HERE / "probe_info_output.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
