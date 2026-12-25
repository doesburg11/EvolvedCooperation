# Rung 17i: refusal cost with a matched-drain control (stage 37 on the site)

Rungs 17g and 17h repeated a third time with two changes. Does established helping last in the grid model because refusing
someone in bad standing saves the refuser the cost of helping, or would taking the same energy without removing that saving
also make it collapse? Four arms: no charge (A0), a charge of 0.5 or 1 times the cost of helping on refusals by standing (A05,
A1), and the matched-drain control Am (the full charge on every meeting with someone seen in bad standing, whatever the donor
does, so refusing still saves the cost). Unpaid charges count against validity only up to each run's first fall (a rule
chosen after seeing rung 17h's numbers, disclosed). New seeds.

- Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md) (approved 2026-12-25; design check disclosed: Am took 1-10%
  more energy than A1, unpaid 0.2-0.3% in both)
- Code: `model.py` (rung 17h's model with the charge mode rmode), `refuse_run.py`, `run_refusal.py`, `tests/`
- Run: `./run_all.sh` (about 130-140 CPU-hours)

**Status:** C1, C2 and C3 supported (2026-12-25), valid by the unpaid measure up to each first fall (chosen after seeing rung 17h, disclosed). Established helping lasted in 99, 78 and 4 of 100 runs with
refusals charged 0, 0.5 and 1 times the cost of helping, and in 100 with the matched drain (which took about 30% more energy
than the full charge on refusals, but kept the saving). Consistent with helping lasting here because refusing saves the
refuser the cost; Am also differs in who pays, so the saving is not shown to be the only cause. Details in
[RESULTS.md](RESULTS.md).
