"""Closed-form (linear algebra) first-passage time of a NEUTRAL two-label Moran chain with symmetric mutation.
Used only to size how fast a neutral label share drifts in a group of ~30 (no selection, no punishment, no grazing)."""
import numpy as np

def fpt(N, u, thr_frac, start):
    # state i = number of label-A individuals; one event = one birth replacing one random individual
    thr = int(np.floor(thr_frac * N))  # absorbed when i <= thr
    up = np.zeros(N + 1); dn = np.zeros(N + 1)
    for i in range(N + 1):
        pA = (i / N) * (1 - u) + (1 - i / N) * u       # offspring is A
        up[i] = pA * (1 - i / N)                         # replaces a non-A
        dn[i] = (1 - pA) * (i / N)                       # offspring non-A replaces an A
    states = list(range(thr + 1, N + 1))
    idx = {s: j for j, s in enumerate(states)}
    A = np.zeros((len(states), len(states))); b = -np.ones(len(states))
    for s in states:
        j = idx[s]
        A[j, j] = -(up[s] + dn[s])
        if s + 1 <= N: A[j, idx[s + 1]] = up[s]
        if s - 1 > thr: A[j, idx[s - 1]] = dn[s]
    t = np.linalg.solve(A, b)
    return t[idx[start]] / N  # in generations (N birth events)

for N in (24, 30, 32, 64):
    for u in (0.01,):
        print(f"N={N} u={u}: mean generations for a neutral label to fall from 100% to <=27%: {fpt(N, u, 0.27, N):.0f}; "
              f"from 70%: {fpt(N, u, 0.27, int(0.7 * N)):.0f}; from 50%: {fpt(N, u, 0.27, int(0.5 * N)):.0f}")
