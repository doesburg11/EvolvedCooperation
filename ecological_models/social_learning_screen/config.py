"""Single source of truth for the screen."""
import numpy as np
# Part A (Rogers 1988): his derivation assumes that genes change much more slowly than culture;
# rare mutation and weak selection are our way to come close to that
A = dict(n=100_000, gens=130_000, burn=30_000, b=0.03, c=0.5, s=0.0, mu=1e-5, start=0.5)
A_SEEDS, A_TOL_SHARE, A_TOL_FITNESS = 20, 0.03, 0.05  # fitness tolerance as a fraction of b
A_U = [0.05, 0.1, 0.2, 0.3]
# Part B world
WORLD = dict(flow=1300.0, upkeep=1.0, d=0.02, e_birth=20.0, e_child=10.0, k_foods=4, n0=1000, max_n=8000)
STEPS, BURN = 100_000, 50_000
MU, SIGMA = 0.01, 0.1
T_LIST, C_LIST, A_LIST = [100, 300, 1000], [2.0, 4.0, 6.0], [0.7, 0.9]  # steps between changes, cost, poor meal
PRIMARY = (300, 4.0, 0.7)
CELLS = [(T, c, a) for T in T_LIST for c in C_LIST for a in A_LIST]
SEEDS = 20
INTRO_BEFORE, INTRO_AFTER, INTRO_N, INTRO_RUNS = 10_000, 1_000, 20, 200
SEED0, WORKERS = 5_000_000, 30
ALL, IS = np.array([0, 1, 2, 3]), np.array([0, 2])
GENE_MU = 0.05
# Registered bars
ALPHA, RISE_FACTOR, GAIN, HOLD_SHARE, HOLD_RUNS, MAP_BAR = 0.01, 2.0, 0.01, 0.5, 18, 12
