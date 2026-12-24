# Rung 17g: refusal cost (stage 35 on the site)

Does strictness, and with it established helping, last in the grid model because refusing someone in bad standing saves the
refuser the cost of helping? Rung 17c's model (320 cells, help worth 3 times its cost, unconditional defectors and
half-helpers arriving every 200 states) with one change: a refusal by standing (the donor would have helped a receiver in good
standing, but refuses this one because it is in bad standing) costs the refuser rcost times the cost of helping (0, 0.5, 1).
At rcost = 1 strictness saves nothing. Established helping from rung 17c's held runs is continued 200,000 states in each arm,
from the same starts and seeds. The question comes from PredPreyGrass `research_notes/large_gain_aimed_help/README.md`
(section 2).

- Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md) (approved 2026-12-24; design check disclosed)
- Code: `model.py` (rung 17f's model with the parameter `rcost`), `refuse_run.py`, `run_refusal.py`, `tests/`
- Run: `./run_all.sh` (about 60 to 120 CPU-hours)

**Status:** invalid, stopped by the registered interim check (2026-12-24): more than 1% of the charges went unpaid
(1.8% and 2.2%). Descriptive only: by state 100,000 helping fell below the floor in 54 of 100 runs with the full charge,
against 1 without. Details in [RESULTS.md](RESULTS.md).
