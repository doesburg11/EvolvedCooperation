"""Settings of the Gavrilets (2012) toy check. Single source of truth for the run scripts.

Values marked "paper" are stated in the paper or its Supplementary Information. Values marked
"ours" are not stated there and were fixed in the pre-registration (README.md).
"""

G = 400                 # paper: number of groups
MU = 1e-3               # paper: mutation probability per gene per generation
MUT_W = 0.05            # paper: mutation effects uniform on [-0.05, 0.05]
RECORD_EVERY = 500      # ours
WORKERS = 10            # ours: parallel processes

# ---- Step 0: engine check on the mate-provisioning model (Figure S3 of the SI).
# No ranks, no faithfulness, no choice, no cost of monogamy.
ENGINE_BASE = dict(N=8, alpha=3.0, beta=1.0, sigma=0.0, omega=0.0, eps=0.0,
                   generations=4000, rank_dependent=False, f_evolves=False, f_init=0.0)
ENGINE_ARMS = {
    "S3_gamma08": dict(gamma=0.8),      # paper: evolves to an intermediate value, mean p 0.84
    "S3_gamma06": dict(gamma=0.6),      # paper: branching, mean p 0.57
}
ENGINE_P_INITS = (0.2, 0.8)             # ours: the paper says "different initial conditions"
ENGINE_SEEDS = (100, 101, 102)          # ours

# ---- Step 0, amended 2026-12-08 after the first engine check was not met (RESULTS.md section 1):
# the same 12 runs, to 20,000 generations; mean p over the records in (0.9 T, T].
ENGINE_AMENDED_GENERATIONS = 20_000

# ---- Step 1: the pair-bonding model (Figure 1 of the paper), plus one arm of ours.
MAIN_BASE = dict(alpha=1.0, beta=3.0, gamma=0.5, rank_dependent=True, f_evolves=True,
                 p_init=0.0, f_init=0.0)    # start at 0 is ours
MAIN_ARMS = {
    # paper, Figure 1A: final mean p 0.01, f 0.08
    "A_N8_small_variation": dict(N=8, eps=0.05, sigma=0.25, omega=1.0, generations=260_000),
    # paper, Figure 1B: final mean p 0.80, f 0.85
    "B_N8_large_variation": dict(N=8, eps=0.05, sigma=1.0, omega=1.0, generations=250_000),
    # paper, Figure 1C: final mean p 0.01, f 0.07
    "C_N16_small_variation": dict(N=16, eps=0.10, sigma=0.25, omega=1.0, generations=145_000),
    # paper, Figure 1D: final mean p 0.65, f 0.70
    "D_N16_large_variation": dict(N=16, eps=0.10, sigma=1.0, omega=1.0, generations=145_000),
    # ours, not in the paper: arm B without the pairing preference
    "E_N8_large_variation_no_choice": dict(N=8, eps=0.05, sigma=1.0, omega=0.0,
                                           generations=250_000),
}
MAIN_SEEDS = tuple(range(200, 210))     # ours: 10 seeds per arm
