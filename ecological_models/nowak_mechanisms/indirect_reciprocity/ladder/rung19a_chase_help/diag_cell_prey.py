"""Rung 19a diagnostic (2026-12-25, RESULTS.md section 5): pure worlds with each prey passing a random cell instead of a
random living individual (lost if the cell is empty), m prey per cell per round, p1 0.1, p2 0.8, beta 0.5; cvar 3 = rung
17c's fixed help (b = 3), cvar 4 = the chase rule. Seeds 9680-9681, 1,000 states. Output as run: data/diag_cell_prey.txt.
"""
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung19a_chase_help import chase_run as CR
def job(a):
    cv, m, k, s = a
    r = CR.run_pure(k, 9680 + s, (0.1, 0.8, 0.5, m, cv), states=1000)
    return cv, m, k, r["mean_n"], r["extinct"]
jobs = [(cv, m, k, s) for cv in (3, 4) for m in (1, 2, 4) for k in "CD" for s in range(2)]
with ProcessPoolExecutor(24) as ex: res = list(ex.map(job, jobs))
for cv in (3, 4):
    for m in (1, 2, 4):
        c = [r for r in res if r[0]==cv and r[1]==m and r[2]=="C"]; d = [r for r in res if r[0]==cv and r[1]==m and r[2]=="D"]
        print(cv, m, "C", [round(x[3],1) for x in c], [x[4] for x in c], "D", [round(x[3],1) for x in d], [x[4] for x in d])
