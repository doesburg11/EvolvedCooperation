# Rung 17f: partial charge (stage 34 on the site)

How large a gain to the population does helping by reputation need in the grid model, with help worth 3 times its cost?
Rung 17e collected all the energy an act of help creates from bystanders (gain about 0); this rung collects a share f of it
(0.8, 0.7, 0.6, 0.5; calibrated gains +16, +30, +51, +87%) and records whether helping arises from none and whether
established helping lasts. Registered decision: GO if, at a gain of about +50% or less (f 0.6 to 0.8), helping is
established in most runs, the shuffled control stays clean and established helping lasts in at least 80 of 100.

- Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md) (approved 2026-12-24; calibration of gains disclosed)
- Code: `model.py` (rung 17e's model with the share `cfrac`), `charge_run.py`, `run_charge.py`, `calib_gain.py`, `tests/`
- Run: `./run_all.sh` (about 190 CPU-hours)

**Status:** registered, running (2026-12-24).
