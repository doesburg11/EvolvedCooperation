# Rung 17h: refusal cost with debt (stage 36 on the site)

Rung 17g repeated with one repair. Does strictness, and with it established helping, last in the grid model because
refusing someone in bad standing saves the refuser the cost of helping? A refusal by standing costs the refuser 0, 0.5 or 1
times the cost of helping. Rung 17g was invalid because refusers with an empty store left more than 1% of the charges unpaid;
here the unpaid part becomes a debt, paid from the refuser's store as soon as it holds any (lost at death, written off every
200 states). New seeds; rung 17g's numbers were seen before registering (disclosed).

- Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md) (approved 2026-12-24; design check disclosed: unpaid 0.16-0.32%
  with the debt, against 1.6-2.3% without)
- Code: `model.py` (rung 17g's model with the debt), `refuse_run.py`, `run_refusal.py`, `tests/`
- Run: `./run_all.sh` (about 75 CPU-hours)

**Status:** invalid (2026-12-25): with the full charge 1.025% of the charges went unpaid (bar 1%), almost all of it
debt lost at death in runs whose helping had fallen. Descriptive only: established helping lasted in 100, 71 and 3 of 100
runs at charges 0, 0.5 and 1. Details in [RESULTS.md](RESULTS.md).
