# Cooperation first, then the habit of copying the majority

**Status (2027-01-01): PASSED, level 1, with a dilemma** (cooperation starting rare spreads, and lasts while cheaters keep arising), in one setting. An exception to the stop
on new cooperation lines, for this one test. **Line closed by the user the same day.**

- From cheaters only, cooperation rose and held in 59 of 60 long runs (45 needed); with random copying, and with the mechanism off, in none.
- A lone punisher's lineage took over 1,507 times against 21 for a neutral marker. Lone cheaters among cooperators never did (0 against 75 and 80).
- **Limits.** Keeping cheaters out may be mostly habit: a defector was not shown to be kept out more strongly than a harmless newcomer. Without punishment 44 of 60 runs held, one short of the bar.
  Pilots in the same world had shown nearly all of this.

Details: [`RESULTS.md`](RESULTS.md).

**Question.** In [`conformist_punishment`](../conformist_punishment/README.md) copying the majority kept cooperation in place, but cooperation was assumed to be
there. Can it arise from a population of cheaters, and is it then kept by a habit that appears later?

**Model.** The same grass commons with punishment and conflict between groups. Everybody starts as a defector who learns from those who earn more. Punishers, contributors, half over-grazers and
majority copiers can only appear by mutation. [`PREREG.md`](PREREG.md) has the rules, tests, pilots and predictions.

**Files.** `model.py` (start, four types, trials; the period itself is imported), `run.py` (the registered run and verdict), `pilot.py`, `data/` (pilots and the registered run), `tests/`.
