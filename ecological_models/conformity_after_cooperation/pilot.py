"""Pilots before registration (PREREG.md, "Seen before registration"). Seeds 9.3-9.6 million.

    OMP_NUM_THREADS=1 .conda/bin/python -m ecological_models.conformity_after_cooperation.pilot
"""
from __future__ import annotations

import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np

from ecological_models.conformist_punishment import model as base
from ecological_models.conformity_after_cooperation import model as M

def first(task):
    """Three types, 10,000 periods from all defectors: D, P and special share around six moments."""
    name, s = task
    prm = {"M": base.arm("ME", f=0.0), "R": base.arm("RE", f=0.0), "P": base.replace(base.arm("ME", f=0.0), v=0.0),
           "MX": base.arm("ME", f=0.0, p=0.0, k=0.0), "M_start30": base.arm("ME", f=0.3)}[name]
    x = base.run_mutation(prm, "allD", 9_300_000 + s, 10_000)["rows"]
    return name, s, [[round(float(v), 3) for v in x[i:i + 20, [1, 2, 4]].mean(0)] for i in (20, 80, 180, 380, 680, 980)]


def resident(s):
    types, rules, G = M.long_run(M.arm("M"), 0.0, 9_500_000 + s)["state"]
    return M.clean(types, np.random.default_rng(s)), rules, G


def control(task):
    """Which mechanism-off control lets single cheaters take over? 250 trials in resident j mod 20."""
    arm, founder, j, res = task
    rows = [M.trial(M.arm(arm), res, founder, 9_520_000 + 250 * j + i, 200_000, [10, 50, 200]) for i in range(250)]
    return arm, founder, sum(r[2] for r in rows), {k: sum(r[0] == k for r in rows) for k in ("I", "M", "lost", "censored")}


def main():
    with Pool(28) as pool:
        a = pool.map_async(first, [(n, s) for n in ("M", "R", "P", "MX", "M_start30") for s in range(8)], chunksize=1)
        res = pool.map(resident, range(20), chunksize=1)
        tasks = [(arm, f, j, res[j % 20]) for arm in ("RX", "PX") for f in (M.D, M.H) for j in range(120)]
        out: dict = {}
        for arm, f, s, n in pool.imap_unordered(control, tasks):
            e = out.setdefault(f"{arm}_{'CDPH'[f]}", dict(sizes=np.zeros((3, 2)), fixed=dict.fromkeys(n, 0)))
            e["sizes"] += s
            e["fixed"] = {k: e["fixed"][k] + n[k] for k in n}
        for e in out.values():
            e["growth_10_50_200"] = (e["sizes"][:, 0] / e["sizes"][:, 1]).round(3).tolist()
            e["sizes"] = e["sizes"].tolist()
        data = dict(columns="D, P, special rule; around periods 200, 800, 1800, 3800, 6800, 9800", first=sorted(a.get()), control=out)
    (Path(__file__).parent / "data" / "pilot.json").write_text(json.dumps(data, indent=None))
    for k, e in out.items():
        print(k, e["growth_10_50_200"], e["fixed"])


if __name__ == "__main__":
    main()
