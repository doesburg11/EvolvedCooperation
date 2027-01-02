# Copying your partner, when you may refuse to copy

**Status (2027-01-02): PASSED, level 1, with a dilemma** (helping that starts rare spreads, and lasts while cheaters keep arising), in one setting. An exception to the stop on new cooperation lines, for
this one test. **Line closed by the user the same day.**

- From cheaters who never copy, helping rose and held in 60 of 60 long runs (45 needed), and in none when individuals copied a random other.
- A lone helper took over in 3,249 of 20,000 trials; a label without effect in 18 of 50,000.
- A lone cheater who never copies took over in 1 of 100,000 trials, where chance gives 40.
- **Limits.** Help costs only 2.3% of what it gives; at 7.7% helping was mostly lost. Half helpers who never copy were kept out less strongly (41 of 200,000, chance gives 80). Pilots had shown most of this. Costs and benefits are set by hand.

Details: [`RESULTS.md`](RESULTS.md).

**Question.** In the model of Cohen et al. (2021), rebuilt in [`copying_your_partner`](../copying_your_partner/README.md), helping spreads because individuals copy the one they interact with. What if somebody takes the help and never copies?

**Model.** The same lattice. Each individual inherits how willing it is to copy (0 to 1), and this can mutate. There are full helpers, half helpers and cheaters. [`PREREG.md`](PREREG.md) has the rules, tests, pilots and predictions.

**Files.** `model.py` (lattice, long runs, trials), `run.py` (registered run and verdict), `tests/`, `data/main/`.
