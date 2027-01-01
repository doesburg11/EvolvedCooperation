# Pre-registration: social-learning screen (2027-01-01)

Approved by the user on 2027-01-01 ("check the Rogers paper, then start the social-learning screen"). One attempt.
There is no cooperation in this model, so it cannot reach a level; it tests a building block for later work.

**Question.** When the best food changes now and then, does copying others first, and trying for yourself only if the
copied food turns out poor, (1) spread from rare, (2) leave the population better off than without copying, and (3) stay
common while the other ways of learning keep arising?

**Why.** PredPreyGrass Trials 8 and 9 let agents copy the local majority but gave them no way to find anything out.
Rogers (1988), read for this screen: copying spreads from rare until copiers do no better than individual learners, so
the population gains nothing (when copiers never try for themselves). He names as a possible way out that the way of
learning depends on the quality of the information; Enquist, Eriksson and Ghirlanda (2007) call such learners critical.

**Model** (`model.py`, all numbers in `config.py`).
- *Part A, check of the code.* Rogers' model: individual and social learners, two states of the environment. Share of
  social learners and mean fitness against his formula at four rates of change.
- *Part B, the screen.* About 950 individuals with an energy store share a fixed flow of food; births at a threshold,
  death by chance or an empty store. One of 4 foods is best; it changes on average every T steps (an individual lives 50
  steps on average). A wrong food yields a fraction a. Learning is in youth only. Four types: I finds out at birth (cost
  c); G guesses and finds out if the first meal is poor; S copies a random living individual and never finds out; C
  copies and finds out if the first meal is poor. A copy is free.
- *Control:* copies shuffled (the copied food is replaced by a random one). C then behaves exactly as G.
- 18 settings: T 100, 300, 1000; c 2, 4, 6; a 0.7, 0.9. **Primary: T 300, c 4, a 0.7.**

**Tests, in each setting** (20 runs of 100,000 steps per arm, read over the last 50,000; 200 introductions; one-sided
Mann-Whitney tests at 0.01; seeds not used before).
1. *Rises from rare:* 20 random individuals in a population of G become C; their lineage's share 1,000 steps later is
   at least 2 times, and significantly above, both a neutral marker's and that of C with copies shuffled.
2. *Population gains:* with all four types arising by mutation (1% of births), the mean population is at least 1% above
   the better of I alone and G alone, and significantly above both. Required for runs started from all G and for runs
   started from all S. This compares the evolving mix with two populations that do not copy; it does not isolate the
   information in the copies, for which the gain over the same mix with copies shuffled is reported.
3. *Holds:* in those runs C averages at least half of the population (C individuals summed over steps, divided by all
   individuals summed over steps) in 18 of 20 runs, from each start, and its share is significantly above the shuffled
   control's.

**Verdict.** INVALID if Part A misses (share within 0.03 of the formula, mean fitness within 0.05 b of individual
learners' at every rate), or any run reaches the size limit (8,000) or dies out. Otherwise PASSED if the primary setting meets
all three tests: BROAD if at least 12 of the 18 settings do, else NARROW. Otherwise NOT PASSED.

**Outside the verdict:** S with I only (does Rogers' result, no gain for the population, hold with births?); copying and
trying as genes that change in small steps; the mix of types in every setting.

**Seen before registering** (pilots on other seeds, 4 to 6 runs per arm). The primary setting met all three tests
comfortably (labelled share 0.23 against 0.03; population +3.3%; C at 94%), so its pass is close to a formality. In the
setting T 100, c 6, a 0.9, C rose but S outnumbered it (60% to 34%), so that setting is expected to fail test 3. T 100,
c 2, a 0.9 gained 0.97%, at the bar of test 2. T 1000, c 4, a 0.7 met all. What is open is how broad the result is. In
Part A the first settings (stronger selection, more mutation) gave shares 0.04-0.05 below the formula; the gap closed
with rarer mutation and weaker selection. The formula assumes genes that change much more slowly than culture; those
settings are our way to come close to that, and they are the registered ones.

**Forecast.** INVALID 3%. Primary passes 95%. BROAD 65%, NARROW 30%. If it passes, chance that cultural learning later
leads to level 3 (cooperation rises from a rare start, clearly above a control): about 5%.

**Not shown even if passed:** anything about cooperation; learning in adulthood; copying from neighbours or parents; that
the same holds in PredPreyGrass.

**Review before the run** (Codex, gpt-6.3-astra, 2027-01-01): no high finding; three medium and five low, all taken: test 2
now names both starts, reaching the size limit counts, the verdict rules have their own tests, no rounding before the
tests, the average share and the scope of test 2 are defined, one attempt is enforced by a file, and wording.
