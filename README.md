# EvolvedCooperation

A collection of agent-based models of how cooperation and altruism can evolve. The models use evolutionary
dynamics only (see [Cross-Repo Mapping](#cross-repo-mapping)); the one exception is the `kin_selection/learning`
follow-up, which tests learned helping.

## Success Levels

From 2026-12-19 cooperation results are graded by the two parts of the question "when does cooperation arise, and when
does it last?" (full definitions: [research framework](https://github.com/doesburg11/PredPreyGrass/blob/main/RESEARCH_FRAMEWORK.md)):

- **Level 3, arises:** rare cooperators' lineages grow faster than neutral markers introduced the same way, clearly
  above a control; defectors may stay alongside.
- **Level 2, lasts:** once cooperation is common, each named invader, introduced rare and repeatedly, grows no faster
  than neutral markers and fixes less often than they do.
- **Level 1, arises and lasts (the target):** both, in the same setting, while defectors keep arising by mutation or
  immigration.

Initiation is free here (fixed strategy types) and is not a level. A second label says whether there was a dilemma
(with the mechanism switched off, defectors beat cooperators inside a mixed group, while cooperator groups beat defector
groups); mutual benefit counts but is the easy case. Results recorded before 2026-12-19 keep their wording and verdicts.

**First entries at a level by the full test (2026-12-20):** [`ecological_models/level3_arises/`](ecological_models/level3_arises/RESULTS.md)
re-tested two models with neutral markers and a mechanism-off control. Kanwal & Gardner (help to patch-mates):
**level 3, dilemma** (500 helper founders, each alone in its patch, out-grew 500 neutral marker founders 64x and 7.7x at
generation 100; with juveniles shuffled 1.8x and 1.25x, with 95% intervals that include 1 (lower bounds 0.58 and 0.90); the shuffle changes more than relatedness). Indirect reciprocity, rung 17b's model: **level 3**, dilemma not shown in that test (discriminators from 2%
took over in 62/100 runs, 0/100 with shuffled reputations; markers mostly lost by drift). Lasts not tested in either.
A registered lasts test for Kanwal & Gardner at 1,000 breeders
([`ecological_models/level2_lasts_kg/`](ecological_models/level2_lasts_kg/RESULTS.md)) **passed at the second attempt**
(2026-12-21; the first was inconclusive, stopped at its budget check): in the primary cell (two breeders per patch)
unconditional defectors and half-helpers each fixed less often and grew more slowly than neutral markers (D0: 0 against
64 fixations; Dhalf: 12 against 60), and with juveniles shuffled across patches both spread. So Kanwal & Gardner is
level 2 at 1,000 breeders, dilemma. **Level 1 passed (2026-12-22,
[`ecological_models/level1_kg/`](ecological_models/level1_kg/RESULTS.md), one attempt):** at 1,000 breeders a rare
helper left more descendants than neutral markers (5.9 times by generation 50; 12,215 against 47 fixations; with the
shuffle 0.75, none fixed), helpers lost ground
in mixed groups without kin structure (dilemma), and in 20 of 20 runs of 200,000 generations helping rose from zero to
about 0.38 and its 1,000-generation moving average stayed above the floor of 0.24 while D0 and Dhalf immigrants kept arriving and mutation went on (shuffle:
about 0.10 in 20 of 20). So Kanwal & Gardner is **level 1 at 1,000 breeders (n = 2, c = 0.8), dilemma**, against the
two named invaders, the first entry at level 1; an island model, not predators in PredPreyGrass. The shuffle changes
more than relatedness.

**Indirect reciprocity, lasts (2026-12-22, [`ecological_models/level2_lasts_ir/`](ecological_models/level2_lasts_ir/RESULTS.md), one attempt): passed, level 2 at 320 cells, dilemma.** In rung 17a2's model shrunk to 320 cells (arises was tested at 2,000), single unconditional defectors and half-helpers, introduced rare in 12,700 trials each, never fixed (0 against 46 and 42 neutral-marker fixations) and their lineages stayed far smaller than the markers'; with reputations shuffled both spread (fixed in 51% and 34% of trials). Unconditional cooperators were also selected against in the intact world (partial test, no control). Not level 1: arises and lasts at different sizes, no run with defectors arising; help worth 3 times its cost by assumption.

**Indirect reciprocity, level 1 (2026-12-22, [`ecological_models/level1_ir/`](ecological_models/level1_ir/RESULTS.md),
one attempt): passed at 320 cells, against D0 and Dhalf, dilemma**, under the user's reading that helping must hold once
it has risen from a rare start. 6 discriminators scattered among defectors took over in 413 of 2,500 trials against 36
for neutral markers (none with reputations shuffled); with reputations shuffled discriminators lost everything in mixed
groups, while a world of them held 320 individuals against 97 for defectors; in 200 runs of 100,000 states with
mutation and 499 D0 and Dhalf immigrants each, helping rose from the rare start in 30 and held in all 30 (0 of 200
shuffled). Only 15% of rare starts rose; helping also rose later by mutation in 63 more runs (unregistered). The benefit
of help is assumed (3 times its cost); not PredPreyGrass.

## Main Achievements

As of 2026-11-22. Every result holds only for the model and settings it was run with; details, controls and
caveats are in each module's README or RESULTS file.

1. **A Python port of the Ethnocentrism model that passed its comparison with NetLogo, and evidence that
   ethnocentrism falls sharply when colour no longer tracks descent** (how often help is given hardly changes) ([`ecological_models/ethnocentrism/`](ecological_models/ethnocentrism/README.md),
   [RESULTS](ecological_models/ethnocentrism/RESULTS.md)). The port of the NetLogo model (Hammond & Axelrod 2006)
   showed no clear difference from NetLogo in any of 81 pre-registered experiment × metric comparisons. A numba
   version is 4-8× faster and replays every committed run bit for bit. Added lineage tracking shows that colour
   works as a kin cue: same-colour neighbours descend from the same immigrant in 90% of pairs, different-colour
   neighbours in 18%. Five pre-registered experiments followed:
   - making colour random at birth cut the ethnocentric share from 75.5% to 12.9%;
   - with the own-colour meeting share roughly matched, it was still 43 points lower (75.5% vs 32.4%), so the drop
     is not only fewer own-colour meetings;
   - randomly swapping agents' positions every tick, which removed the excess of related neighbours, cut
     cooperation from 75.6% to 11.0% of meetings under random colour;
   - with wide offspring dispersal, cooperation collapsed (75.6% to 4.2%) and inherited colour did not rescue it;
   - a Hamilton's-rule prediction made in advance from neutral relatedness got the direction of the late-run change
     in helper share right in all 8 cells far from the threshold (r·b/c = 0.5 or 2, relatedness 0.23-0.79), and in 6 of 8 near
     it (2 unclear, none reversed).

   The experiments narrow, but do not rule out, other differences between the arms. In a lattice model like this
   one, kin selection and spatial (network) reciprocity describe the same process.
2. **The five Nowak mechanisms side by side on one Moran engine**
   ([`moran_models/nowak_mechanisms/`](moran_models/nowak_mechanisms/README.md),
   [findings](moran_models/nowak_mechanisms/findings.md)). Kin selection, direct and indirect reciprocity, network
   reciprocity and group selection run on a shared fixed-population update rule. The investigation separated
   *origin* (spread from rare), *amplification* and *maintenance*: direct reciprocity maintains cooperation
   among reciprocators but only weakly invades from a single mutant, while spatial kin selection spread from rare
   in 5 of 5 seeds. Its comparative conclusion is that kin selection is the most biologically robust initiator
   tested, because its precondition (offspring stay near parents) is supplied by local reproduction, not
   because no other mechanism can start cooperation. In those runs a helper keeps part of its own benefit, so the
   spread is weak altruism (no net direct cost); under the broad definition used in this repo
   ([`kin_selection/README.md`](ecological_models/nowak_mechanisms/kin_selection/README.md), Definition and Goal)
   that is a warm-up, not kin selection itself. The first costly-helping result appears later, in the ladder (item 4).
   In a fixed population, from a cooperative start and over 2,000 generations on the rebased q = 0.8 setting, the
   separate indirect-reciprocity ladder met its public-record maintenance endpoints through partial observation, both
   error types, unconditional cooperators and mutation (rung 4b: 96/100 test runs versus 0/100 shuffled controls).
   Its tested private-views rung did not meet the next registered bar (rung 5a: 45/100 versus 80 required; control
   0/100). Under its hard stop, that line ends at rung 4b; a reopened ecological ladder ended at rung 17a2, and a later
   diagnostic found helping there kept only when neighbours saw at least 5% of acts (0/20 runs at 2%); see
   [`indirect_reciprocity/ladder/RESULTS.md`](ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/RESULTS.md).
3. **Ecological versions of all five mechanisms**
   ([`ecological_models/nowak_mechanisms/`](ecological_models/nowak_mechanisms/README.md)). The same mechanisms
   with sexual reproduction, life histories and energy instead of a Moran update. All five passed their
   proof-of-mechanism ablations (5 seeds, 500 steps), direct reciprocity only weakly. In four of them the
   load-bearing channel was reproductive assortment (offspring placement or mate choice), not the benefit routing
   in Nowak's conditions. Later controls found the ecological kin-selection evidence confounded: helper care there
   keeps the population alive, and no tested survival floor kept a no-helper population alive, so the controls
   cannot separate the trait's spread from care-dependent persistence
   ([`kin_selection/floor_control/`](ecological_models/nowak_mechanisms/kin_selection/floor_control/RESULTS.md)).
   Learned instead of inherited helping gave no detectable persistence benefit over a small constant care effort
   ([`kin_selection/learning/`](ecological_models/nowak_mechanisms/kin_selection/learning/README.md)).
4. **A stepwise rebuild from the Moran model towards ecology: the kin-selection ladder**
   ([`kin_selection/ladder/`](ecological_models/nowak_mechanisms/kin_selection/ladder/README.md),
   [RESULTS](ecological_models/nowak_mechanisms/kin_selection/ladder/RESULTS.md)). Adding one ingredient per
   pre-registered step:
   - costly help to neighbours spread only with local replacement (b/c 12: 20/20 seeds against 0/20 with global
     competitors), the ladder's one result for kin selection by viscosity with a real cost to the helper;
   - care for one's own young kept spreading through survival effects, ages, energy stores, birth costs, breeding
     and starvation cutoffs and a limited renewable resource (19-20/20 against 0/20 at every step). It spread just
     as well without local settlement. Under the broad definition used here (costly help to relatives by descent,
     offspring included; see `kin_selection/README.md`), this is kin selection through parental care, on an almost-full
     lattice, not kin selection among non-offspring relatives;
   - the rung with empty space produced no passing result (steps R5a-R8; R5b was skipped), and the line was closed
     at a hard stop agreed in advance. Under the replacement lottery the lattice stayed almost full whatever the
     energy rules; parent-driven births (R8) created vacancies, but care for own young then missed the endpoint.
     Every achieved step had a fixed population size. On 2026-11-24 step 5 was reopened as a smaller step, on the K1
     base without energy ([`ladder/STEP5_RESTART.md`](ecological_models/nowak_mechanisms/kin_selection/ladder/STEP5_RESTART.md));
     not met (care at b/c 6 still rising but 4/20 at the endpoint; a fixed-occupancy version 2/20), hard stop reached.
5. **Unconditional food sharing works against cooperative big-game hunting**
   ([`ecological_models/stag_hunt_sharing/`](ecological_models/stag_hunt_sharing/README.md)). In 1560 runs of a
   spatial stag hunt, sharing a catch with everyone nearby never raised the share of stag hunters and, at sharing
   fractions of 0.5 or more, ended stag hunting in every condition of the main sweep. Sharing radius and diminishing returns
   made little difference. Its prediction, made beforehand, was consistent with the later null result of the
   learned-hunter `deer_food_sharing` experiment in PredPreyGrass; this simpler model was not a test of that one.
6. **Four website-facing ecological models with browser replays**: spatial altruism, spatial Prisoner's Dilemma,
   cooperative hunting and retained benefit (see [Cross-Model Synthesis](#cross-model-synthesis)). Together they
   support a modest claim: cooperation persists only where the ecology returns enough of its benefit to cooperators
   or copies of the cooperative rule (*no cooperation without feedback*); without that, selfish behaviour usually
   wins. A pre-registered sweep of the retained-benefit model (all four predictions met) is the most direct test of
   this so far; there, in an exploratory look, where the rise starts lines up descriptively with whether a lone helper's own share
   covers its cost.
7. **An integrated hunter-gatherer band model**
   ([`behaviorally_anchored_model/`](behaviorally_anchored_model/README.md)) combining reciprocity bonds,
   reputation, norms, bands with territories and raids, households, child care, local foraging and social learning.
   It is built and runnable; it has no registered result yet.

**Across these lines** (a qualitative reading, subject to each model's controls), cooperation spread most often
where local reproduction itself created assortment (relatives as neighbours, partners or mates). Where the tests
broke that link (random colour, shuffled positions, wide dispersal, global replacement), helping usually declined. From the ethnocentrism experiments onward the work follows
one method: a pre-registered test with its own same-batch control, exact replays of earlier runs, and an
independent code review before the registered runs.

## Module Map

| Module | What it is | Status |
| --- | --- | --- |
| [`ecological_models/ethnocentrism/`](ecological_models/ethnocentrism/) | Hammond-Axelrod port with lineage tracking | closed 2026-11-22 |
| [`ecological_models/nowak_mechanisms/`](ecological_models/nowak_mechanisms/) | Ecological versions of the five Nowak mechanisms | all five built |
| [`ecological_models/nowak_mechanisms/kin_selection/`](ecological_models/nowak_mechanisms/kin_selection/) | Base ecological kin-selection model, with follow-up lines in `learning/`, `floor_control/`, `bonus_care/` and `ladder/` | follow-ups all closed or stopped (2026-11-18 to 11-20) |
| [`ecological_models/stag_hunt_sharing/`](ecological_models/stag_hunt_sharing/) | Spatial stag hunt with food sharing | done 2026-11-11 |
| [`ecological_models/altruistic_punishment/`](ecological_models/altruistic_punishment/) | Boyd et al. (2003) altruistic punishment with group conflict, then a grass commons with imitation and with births | 2026-12-11: replication met; commons level 2 not met with imitation (9/20 vs 15) or with births (12/20); with births, spread from one cooperative group met (16/20); defectors about 0.2 vs 0.7 without punishment; 2026-12-12: step 4 (starvation, variable group size) stopped at design for futility (level 2 predicted ~8%); line closed |
| [`ecological_models/restrained_grazing/`](ecological_models/restrained_grazing/) | Pepper & Smuts (2000): restrained vs unrestrained foragers on patchy, regrowing plants; the paper reports selection between patches, without kin or group conflict | 2026-12-12: replication of the frequency patterns met (Tables 2 and 3, 10 seeds per cell; selection decomposition not measured); step 2 (mutation): level 2 and level 1 met in the registered cell, also with random offspring placement; step 3 (dilemma test): within-patch selection favours over-grazers short-run, but over-grazing lowers the forager's own lifetime offspring, so restraint pays the individual here (closer to the easy case); step 4 (80 settings mapped, two confirmed on fresh seeds): in one setting over-grazing does pay the individual and costs its patch-mates, yet rare over-grazers that take 99% are selected out; step 5: this needs offspring to stay in the parent's patch, and milder over-grazers (60-90%) take over, so restraint is not stable |
| [`ecological_models/camp_fire_screen/`](ecological_models/camp_fire_screen/) | Costly fuel for a shared fire that lowers the upkeep of everybody in the camp, with living prey; fuel and following warm camps evolve | 2026-12-22: not passed, closed; helping arose, stayed and was lost in both controls at fuel costs over a factor 1.36 (1.5 needed); followers of warm camps went with the narrow range |
| [`ecological_models/camp_fire_gate/`](ecological_models/camp_fire_gate/) | The camp fire with camps that refuse or expel predators seen to bring too little fuel (evolving strictness, crowding beyond 7 at a fire); one short evolving trial | 2026-12-24: STOP, closed; at cost 2.9 the gate kept fuel 0.23 (0.25 needed), lost at 3.5; shuffled gate and matched random refusal lost helping like no gate; crowding alone took most of the camp fire's helping |
| [`ecological_models/camp_fire_level_test/`](ecological_models/camp_fire_level_test/) | The camp fire at one fuel cost (1.90), put to the research framework's full test: single never-helpers and half-helpers among helpers and single helpers among non-helpers, each against neutral markers and in both controls, a dilemma measure, and a long run from no helping with cheaters arriving | 2026-12-31: passed, level 1 with a dilemma at this cost, against never-helpers and half-helpers: single cheaters among helpers never fixed in 100,000 trials each (markers 78 and 80), a single helper among non-helpers that follow warmth fixed 902 times (marker 115), and from no helping mean fuel rose and held in 100 of 100 long runs with cheaters arriving (controls 0 of 100); one cost, helpers of equal fuel in the lasts trials, warmth rule set by hand; hard stop |
| [`ecological_models/camp_fire_hunting_range/`](ecological_models/camp_fire_hunting_range/) | The camp fire at fuel cost 1.90 with hunting closer to home: the screen's four checks at hunting ranges 3 (reference), 2, 1 and 0 camps, everything else unchanged | 2026-12-31: not passed, closed; the checks held at ranges 3 and 2; at range 1 (9 grounds) helping did not reliably arise (11 of 20 runs, 18 needed) or stay (17 of 20); at range 0 it was lost; without following (reported) it stayed at every range; no level claimed |
| [`ecological_models/camp_fire_following_check/`](ecological_models/camp_fire_following_check/) | What following warm camps does to the camp fire when hunting is local: every arm with following and without, both controls, at hunting ranges 3 (reference), 1 and 0, fuel cost 1.90 | 2026-12-31: passed, closed; at ranges 1 and 0 the four checks held when nobody could follow (20 of 20 runs arose and stayed), and fuel was lower with following (0.35 against 0.55 on 9 grounds, 0.006 against 0.51 on the own ground); the drop was larger than with wide hunting (0.48 against 0.55); which part of following does it was not tested; no level claimed |
| [`ecological_models/camp_fire_join_limit/`](ecological_models/camp_fire_join_limit/) | Is the limit on places what keeps followers of warm camps out? The limit on joining a camp as a setting of its own (none, 14, 10, 7), apart from the 14 places for newborns, in every arm with following and both controls, at hunting ranges 3 (reference), 1 and 0, fuel cost 1.90 | 2026-12-31: not passed, closed; with 9 grounds a limit of 7 or 10 gave the four checks (helping arose and stayed in 20 of 20 runs; with 14: 17 and 16) and more fuel (0.54 against 0.36); with the own ground only helping was lost at every limit, also where 85% of the looks at a warmer camp were turned away; with 49 grounds fuel was lower without a limit (0.32 against 0.48) but helping still met the checks; the reading "full camps keep followers out" is not confirmed as a whole; no level claimed |
| [`ecological_models/camp_fire_random_moves/`](ecological_models/camp_fire_random_moves/) | Is helping lost on the own ground because newcomers arrive, or because they arrive where it is warm? Predators move to camps drawn at random, at six chances, against moves to warmer camps, with hunting on the own ground only and at the fuel cost of 1.90; one more arm leaves as for warmth and lands at random | **PASSED 2026-12-31, closed**: random moves at least as frequent as moves to warmer camps at their most kept helping (20 of 20 runs from each start, fuel 0.44; 0.52 with no moves, 0.006 with moves to warmer camps); random moves lowered fuel step by step, and at four times that rate helping missed the bars; leaving as for warmth and landing at random lost helping too (0.018), so the choice of warm camps is not shown to be the cause; no level claimed |
| [`ecological_models/camp_fire_travel_cost/`](ecological_models/camp_fire_travel_cost/) | Does a price on moving undo the loss of helping on the own ground? A move to a warmer camp costs the mover the upkeep of 1, 2, 4, 8 or 16 steps, against free moves and no moves, with both controls; a second kind of follower can evolve a bar for the warmth a move must gain; everything at fuel cost 1.90 with hunting on the own ground | 2027-01-01: not passed, closed; no price brought helping back: up to 8 steps of upkeep helping was lost as with free moves, at 16 steps it never arose from nobody helping (0 of 20 runs) and 9 of 20 runs met the bar from everybody helping; moves fell little (91 to 99% of the free rate up to 8 steps); no level claimed ([RESULTS.md](ecological_models/camp_fire_travel_cost/RESULTS.md)) |
| [`ecological_models/camp_fire_crowding_check/`](ecological_models/camp_fire_crowding_check/) | Does the loss of helping on the own ground go together with crowded warm camps? A measurement, no new rule: seven settings run before (no moves, moves to warmer camps, random moves, leaving for warmth and landing at random, a limit of 7, and 9 and 49 grounds), counting per predator and step what goes together with its own fuel: the food its hunt brings, the warmth it gets, the members of its camp and who moved in; fuel cost 1.90 | 2027-01-01: registered verdict stage gave no verdict (it stopped at a check of the data over a margin of rounding); the amended stage, fixed and reviewed before it ran: PASSED, closed; with moves to warmer camps on the own ground helping was lost in 20 of 20 runs from each start and in every run those with more fuel sat in fuller camps, where the hunt brought less, and lost more in food than they got in warmth (2.65 and 2.75 against 1.45 and 1.36 times the fuel's cost); without moves and with random moves food and warmth together rose with own fuel; limits: less food with more fuel also without moves, the warmth differs by more than the food, and helping was also lost in two settings where the food lost only about equals the warmth; a pattern, not shown to be the cause; no level claimed ([RESULTS.md](ecological_models/camp_fire_crowding_check/RESULTS.md)) |
| [`ecological_models/camp_fire_food_at_home/`](ecological_models/camp_fire_food_at_home/) | Does helping come back on the own ground when a move no longer changes where a predator hunts? One rule changed by hand: a predator that moves to a warmer camp keeps hunting on the ground it started on (a second arm: its offspring born in the camp keep that ground too), against no moves and moves with the hunt going along, with both controls; fuel cost 1.90 | 2027-01-01: not passed, closed; the reference held, and with the rule changed fuel was higher (0.20 and 0.44 against 0.006 with the hunt going along) and predators moved more often, but helping was kept in 5 and in 16 of 20 runs (18 needed from each start; lost in 13 and 3): the registered "in between"; so in this model the rule raised the fuel without bringing helping back at the bars, and which of the things the rule changes raised it is not shown; where helping was rare more own fuel still went with a lower balance of energy there (the food slope above the one without any moves, the warmth slope close to the one with the hunt going along); in the second arm, outside the verdict, helping arose and stayed in 20 of 20 runs from each start (fuel 0.58; it changes more, a lead and not a cause); the control with newborns at random missed its bar in both arms; no level claimed ([RESULTS.md](ecological_models/camp_fire_food_at_home/RESULTS.md)) |
| [`ecological_models/camp_fire_warmth_at_home/`](ecological_models/camp_fire_warmth_at_home/) | Does helping come back on the own ground when the fire of a camp does not warm a predator that moved in? A second rule changed by hand, on top of newcomers that keep hunting at home: a predator that moves is warmed by its own fuel only (other arms: that rule without the hunt at home; its offspring in the camp not warmed either; following held fixed), against no moves, moves, and the hunt at home alone, with both controls; fuel cost 1.90 | 2027-01-01: not passed, closed; the reference held (the hunt at home alone kept helping in 11 and 14 of 20 runs), and with the rule for warmth added helping met the bar in 0 of 20 runs from nobody helping and in 15 of 20 from everybody helping (18 needed from each start); from nobody helping fuel was lower than with the hunt at home alone (0.06 against 0.31), and no run had helping kept together with moves at the bar; outside the verdict, with a newcomer's offspring not warmed either helping arose and stayed in 20 of 20 runs from each start with very little following (0.09 moves per 1,000 predator-steps, a fifth of the bar), and with following held fixed the hunt at home alone kept helping in 19 and 20 of 20 runs while predators kept moving (forecast: a miss; not explained, no controls run); which of the things the rule changes lowered the fuel is not shown; no level claimed ([RESULTS.md](ecological_models/camp_fire_warmth_at_home/RESULTS.md)) |
| [`ecological_models/camp_fire_fixed_following/`](ecological_models/camp_fire_fixed_following/) | Does the one setting of the test before that kept helping repeat, with its controls? With hunting on the own ground and newcomers that keep hunting at home, following is held fixed by hand: every predator looks at another camp whenever it can and the habit cannot change (other arms: held fixed at 0.9; evolving from a start at 1; each with both controls; held fixed at 1 with the hunt going along), against no moves, moves, and the hunt at home with following evolving from 0; fuel cost 1.90 | 2027-01-01: not passed, closed (forecast PASSED about 18%); the reference held, and with following held fixed at 1 and the hunt at home helping arose and stayed in 20 of 20 runs from each start while predators moved 2.27 and 2.15 times per 1,000 predator-steps (bar 0.48), and it was lost in 20 of 20 runs from each start with a random fire; but with newborns in a random camp it was lost in 3 and 2 of 20 runs only (18 needed; kept in 8 and 11, fuel 0.26 and 0.27), so the run does not show that helping there needs newborns to start near their mother; outside the verdict, with following held fixed at 1 and the hunt going along helping was lost in 20 of 20 runs from each start (with following held fixed at 1 helping met the bar with the hunt at home and not without it, in this model), and held fixed at 0.9 or evolving from 1 or from 0 helping met the bar from everybody helping (20, 19 and 18 of 20 runs) and missed it from nobody helping (13, 14 and 15); none of the three registered readings of why is made; no level claimed ([RESULTS.md](ecological_models/camp_fire_fixed_following/RESULTS.md)) |
| [`ecological_models/camp_fire_random_birth_length/`](ecological_models/camp_fire_random_birth_length/) | What becomes of helping in the control with newborns in a random camp when the runs are five times as long? The tested setting of the test before (hunting on the own ground, newcomers that keep hunting at home, following held fixed at 1) and its two control worlds, run for 1,000,000 steps, with two outcomes registered beforehand: helping falls (lost at the bar) or holds (above the bar for lost, no fall, above the level with a random fire); fuel cost 1.90 | 2027-01-01: HOLDS (forecast 70%). Over steps 500,001 to 1,000,000 the tested setting kept helping in 20 of 20 runs from each start and the random fire lost it in 20 of 20; with newborns in a random camp it was lost in no run: fuel above 0.15 in 20 of 20 runs from each start (0.27 and 0.26), over the last fifth differing by -0.010 and +0.003 from its level at the length of the test before, and 0.21 and 0.19 above the random fire's. By the registered bars the miss of the test before was not a matter of runs five times too short. Helping there is not kept at the screen's bar either (13 and 8 of 20 runs); every run reached both 0.15 or less and 0.25 or more there (a look after the verdict). What holds it there was not tested; no level claimed ([RESULTS.md](ecological_models/camp_fire_random_birth_length/RESULTS.md)) |
| [`ecological_models/camp_fire_random_birth_cause/`](ecological_models/camp_fire_random_birth_cause/) | What holds helping in the control with newborns in a random camp? That setting of the two tests before (hunting on the own ground, newcomers that keep hunting at home, following held fixed at 1) run again with one change each: a tenth of the fuel mutations from step 200,001, and nobody able to move; each change is also made to the setting with newborns near their mother, and for each two outcomes are registered beforehand (helping lost at the bar, or still there less than 0.05 below its level); the setting with both changes is not run; 360 runs of 1,000,000 steps; fuel cost 1.90 | 2027-01-01: MOVES (forecast 6%; lost with either change 57%), closed. The reference held. With a tenth of the fuel mutations helping with newborns in a random camp was not lost (1 and 0 of 20 runs) and fuel stood higher, not lower (0.44 and 0.44 against 0.27 and 0.29; kept in 19 and 18 of 20 runs, a registered count); with nobody able to move it was lost in 20 of 20 runs from each start (fuel 0.04), while no moves with newborns near their mother kept it in 20 of 20. So that level did not need the usual supply of fuel mutations, and the fall that was forecast did not come; it goes with moves, and what holds it is not resolved. With a random fire fuel did fall with the supply (0.008 against 0.06). Not shown: that moving makes fuel pay those who bring it (more own fuel still went with fewer births less deaths among predators of the same step), what about moving matters, or anything where following can evolve (held fixed by hand). No level claimed; hard stop |
| [`ecological_models/camp_fire_fall_trace/`](ecological_models/camp_fire_fall_trace/) | What is a fall of helping made of where newborns start in a random camp? The two random-birth settings of the test before (the usual rate of fuel mutations, and a tenth of it) run again with a record of descent that only watches, no rule of the world changed: per fall, whether its low-fuel predators descend from lines that came to low fuel after helping last came up (test A); and whether low-fuel mutants of helpers, born while low fuel was rare, leave more descendants 5,000 steps later than twin newborns whose fuel did not change (test B); two settings beside the verdict for test B (newborns near their mother; a random fire as the check that the method can see a large excess); 720 runs; fuel cost 1.90 | 2027-01-01: NO EXCESS FOUND (forecast 61%), closed. With newborns in a random camp, no excess of descendants was found for low-fuel mutants of helpers born while helping was up and few predators brought low fuel: 5,000 steps later they had 0.97 times as many as their twins at the usual rate (interval 0.86 to 1.10; SAME) and 0.87 with a tenth of the fuel mutations (0.78 to 0.97; FEWER); the same count gave 4.90 with a random fire (4.06 to 6.02; the check of the method passed) and 0.52 with newborns near their mother (0.48 to 0.56). Falls made of new low-fuel lines: 172 of 325 at the usual rate (53%; BOTH) and 99 of 133 with a tenth (74%; UNCLEAR); at the median nine tenths of a fall's low-fuel predators were of one or two lines, the largest of which had come to low fuel tens of thousands of steps before. So a fall started by a low-fuel mutant that gains among helpers from the moment it is rare is not supported (and not excluded); helping is not shown to be protected there either. Not shown: what makes a low-fuel line take over, why falls were rarer with fewer mutations (0.48 against 3.83 per 100 rows with helping up), how helping comes back, anything where following can evolve. No level; hard stop. |
| [`ecological_models/camp_fire_low_fuel_share/`](ecological_models/camp_fire_low_fuel_share/) | From which share do low-fuel predators grow among helpers, where newborns start in a random camp? The share (2% to 50%) is set by hand in a settled world of helpers without mutation, and its growth over 2,000 steps is measured; beside it newborns near their mother, nobody able to move, and two checks of the method (a random fire; a kind that differs by a label only); 78,000 short runs; fuel cost 1.90 | 2027-01-01: GROWS AT THE HIGHER TESTED SHARES (forecast 35%), closed. Low fuel grew at 35% and 50% of the predators; at 2% to 20% it changed little (shrank at 5% and 10%). When nobody could move it grew at every share, with newborns near their mother it shrank at every share; both checks of the method passed. Not shown: why, what happens between the tested shares, how helping comes back, anything where following can evolve. No level; hard stop ([RESULTS.md](ecological_models/camp_fire_low_fuel_share/RESULTS.md)) |
| [`ecological_models/joint_harvest_screen/`](ecological_models/joint_harvest_screen/) | Payoff screen (no simulation): food that takes joint work, without prey, against slackers of every degree and loners | 2026-12-12: not passed, closed; at kinship 0.2 with half of competition local, 0 of 1,350 ecologies robust (68 needed); where joint work held it mostly did so without a dilemma (481 of 513) |
| [`ecological_models/joint_harvest_partner_choice/`](ecological_models/joint_harvest_partner_choice/) | Deterministic screen: joint harvest by pairs who may leave a slacker, with effort and choosiness both evolving | 2026-12-12: not passed, closed; 0 of 1,296 ecologies robust (65 needed); 9 kept joint work in all eight variants but not at neighbouring costs too |
| [`ecological_models/joint_harvest_reciprocity/`](ecological_models/joint_harvest_reciprocity/) | Finite-population screen: joint harvest by pairs whose work depends on the partner's last act; effort, demand and forgiveness all mutate | 2026-12-13: not passed, closed; 0 of 414 ecologies robust (83 needed), work kept in none of 16,560 runs. Diagnostic: in selected settings work lasted in 63% of runs with demand and forgiveness both frozen, in at most 0.2% when either could evolve |
| [`ecological_models/food_calls/`](ecological_models/food_calls/) | Calling others to short-lived food, rebuilt after the reduced model of Torney et al. (2011); calling rate evolves, never-callers and half-callers keep arising | 2026-12-13: not passed, closed; 3 of 4 paper patterns met; in the one setting tested further calling lasted only as a small minority (rate about 6%); never-callers spread when all called, so level 2 not met; one of two controls missed its bar (13/20, 15 needed) |
| [`ecological_models/rotting_meat_exchange/`](ecological_models/rotting_meat_exchange/) | Gifts of carried meat that rots, between lasting partners who keep count; how much to give and how strictly to answer both evolve | 2026-12-17: not passed, closed; giving held in 0 of 24 settings (5 needed). Run twice, because the never-givers of the first run paid back gifts; with true never-givers giving wore down to 2 to 53% of the generous start, and memory of the partner did not keep cheaters out. A short trial with lives 11 times as long: stopped by its registered criteria (0 of 8 settings), though with long partnerships giving averaged 94 to 105% of the generous start against 1 to 6% with shuffled memory; about a third stayed cheaters |
| [`ecological_models/social_learning_screen/`](ecological_models/social_learning_screen/) | Who should learn a changing best food, and how: find out, guess, copy, or copy and then find out if it is poor; no cooperation | 2027-01-01: passed in 16 of 18 settings; copying first and finding out when disappointed spread from rare, left the population 1.0-4.6% larger and stayed common |
| [`ecological_models/conformist_punishment/`](ecological_models/conformist_punishment/) | Grass commons with punishment in which some individuals always copy the majority of their group; cooperation common at the start | 2027-01-01: level 2 passed (once common, the tested cheaters do not spread; arises assumed, not tested): held in 60 of 60 runs, 34 with random copying, 0 with the mechanism off. Also held in 60 of 60 without punishment, and in 0 of 60 from all defectors: it keeps what is common. Closed |
| [`ecological_models/conformity_after_cooperation/`](ecological_models/conformity_after_cooperation/) | The same commons, started from cheaters only; punishers and the habit of copying the majority can appear later by mutation | 2027-01-01: level 1 passed (cooperation starting rare spreads, and lasts while cheaters keep arising), in one setting: held in 59 of 60 long runs, 0 with random copying, 0 with the mechanism off. Keeping cheaters out may be mostly habit: a defector was not shown to be kept out more strongly than a harmless newcomer. Closed |
| [`ecological_models/copying_your_partner/`](ecological_models/copying_your_partner/) | Rebuild of Cohen et al. (2021): helping spreads when individuals copy the partner they interact with | 2027-01-02: replicated, all five checks passed; the lattice maps agree closely with the paper. Also confirmed: copying one's partner less is favoured, and helping then declines. A replication, no goal level |
| [`ecological_models/evolving_willingness_to_copy/`](ecological_models/evolving_willingness_to_copy/) | The same lattice, but each individual inherits how willing it is to copy its partner; cheaters may refuse to copy | 2027-01-02: level 1 passed (helping that starts rare spreads, and lasts while cheaters keep arising), in one setting: held in 60 of 60 long runs, 0 when anyone is copied; a lone cheater who never copies took over in 1 of 100,000 trials. Help costs only 2.3% of what it gives; at 7.7% helping was mostly lost. Line closed by the user the same day |
| [`ecological_models/spatial_altruism/`](ecological_models/spatial_altruism/) | Altruist/selfish lattice (NetLogo port) | website-backed |
| [`ecological_models/spatial_prisoners_dilemma/`](ecological_models/spatial_prisoners_dilemma/) | Spatial PD with movement, energy and inherited strategies | website-backed |
| [`ecological_models/cooperative_hunting/`](ecological_models/cooperative_hunting/) | Predator-prey-grass with a heritable hunt-investment trait | website-backed |
| [`ecological_models/retained_benefit/`](ecological_models/retained_benefit/) | Abstract lattice: how much benefit must return to cooperators | website-backed |
| [`pair_bonding/gavrilets2012/`](pair_bonding/gavrilets2012/) | Rebuild of Gavrilets (2012): male provisioning, female faithfulness and choice | 2026-12-08: three of the four runs in the paper's Figure 1 reproduced, the N = 16 shift far behind the paper (replication not met in full); choice test met; hard stop. Checked against the paper 2026-12-17: traits rise more slowly here than in the paper. Two possible reasons tested the same day, criteria not met: with the gene copies added all four runs are reproduced, but groups of 8 are twice as fast as in the paper; cause unknown. The choice test (random pairs, our addition) is met with added copies too; hard stop |
| [`moran_models/interaction_kernel/`](moran_models/interaction_kernel/) | Shared Moran engine with positive/negative routing kernels | engine |
| [`moran_models/nowak_mechanisms/`](moran_models/nowak_mechanisms/) | Five Nowak mechanisms on the Moran engine, plus direct-reciprocity scaffolds | done |
| [`threshold_models/direct_reciprocity_tft/`](threshold_models/direct_reciprocity_tft/) | Minimal threshold model: TFT against ALLD in a repeated donation game, against `w > c/b` | reproduced 2026-11-26 (maintenance holds above `w*`; rare TFT never spreads) |
| [`threshold_models/group_selection_traulsen_nowak/`](threshold_models/group_selection_traulsen_nowak/) | Minimal threshold model: Traulsen and Nowak (2006) multilevel selection, one cooperator in `m` groups of up to `n`, against `b/c > 1 + n/(m − 2)` | not reproduced 2026-11-26: threshold reproduced for `n` = 5, missed for `n` = 10 (post hoc: selection too strong at `ω` = 0.05) |
| [`threshold_models/indirect_reciprocity_discriminators/`](threshold_models/indirect_reciprocity_discriminators/) | Minimal threshold model: discriminators against ALLD with reputation known with probability `q`, against `q > c/b` | reproduced 2026-11-26 (maintenance holds above `q*`; rare discriminator never spreads) |
| [`threshold_models/kin_selection_siblings/`](threshold_models/kin_selection_siblings/) | Minimal threshold model: sibling alarm calls (after Primer), tested against Hamilton's rule `b·r > c` | Hamilton's rule reproduced 2026-11-26 |
| [`threshold_models/network_reciprocity_lattice/`](threshold_models/network_reciprocity_lattice/) | Minimal threshold model: one cooperator on a 10 × 10 lattice, death-birth updating, against `b/c > (N − 2)/(N/k − 2)` | direction held in all far cells; threshold location reproduced in a second registered test (finite-`N` value, not `b/c > k`), 2026-11-26 |
| [`behaviorally_anchored_model/`](behaviorally_anchored_model/) | Integrated hunter-gatherer band model | built, no registered result |

Third-party reference code (the NetLogo/Java Ethnocentrism sources and two cloned repositories) lives in
[`external/`](external/README.md), which is gitignored and skipped by pytest. Run all tests from the repo root
with `./.conda/bin/python -m pytest` (add `-n 8` for parallel workers). GitHub Actions runs the full suite on every
code push to main ([`.github/workflows/tests.yml`](.github/workflows/tests.yml)).

Each module's README holds its question, design and pre-registrations; its detailed outcomes go in a
`RESULTS.md` beside it (convention in [`AGENTS.md`](AGENTS.md#results-documentation); older modules keep results
inline in their README).

## Cross-Repo Mapping

`EvolvedCooperation` contains the canonical Python implementations for
website-facing cooperation models where cooperation changes through evolutionary
dynamics alone. Lifetime learning is intentionally out of scope here and is
handled in the companion repositories `LearnedCooperation` and
`EvolvedAndLearnedCooperation`.

The cooperation model repositories are separated by mechanism:

- `EvolvedCooperation`: evolutionary dynamics only; lifetime learning is out of scope.
- `LearnedCooperation`: lifetime learning only; evolutionary change is out of scope.
- `EvolvedAndLearnedCooperation`: coupled evolutionary and lifetime-learning dynamics.

The public website `https://humanbehaviorpatterns.org/` is built from the
sibling `human-cooperation-site` repo, so the matching website pages should
stay faithful to the Python implementations here.

For detailed cross-repo mapping and repository maintenance notes, see
`AGENTS.md`.

## Environments
This repo uses a project-local Conda environment stored at `.conda/` so it travels with the workspace and VS Code can auto-select it.

- Interpreter path: `/EvolvedCooperation/.conda/bin/python`
- VS Code setting: see `.vscode/settings.json` (we set `python.defaultInterpreterPath`, point VS Code at the local Conda executable, and use a repo-specific terminal profile instead of fixed-script launch entries)
- Matplotlib cache/config path for VS Code runs: `.vscode/.env` sets `MPLCONFIGDIR=.matplotlib`
- Ruff editor linting: install Ruff into the project environment with `./.conda/bin/python -m pip install ruff`
- Pylance note: `.vscode/settings.json` disables `reportMissingModuleSource` so compiled Matplotlib modules do not produce false-positive import warnings in editor diagnostics

### VS Code Run/Terminal behavior
The workspace is configured so VS Code uses the repo-local `.conda` deterministically:

1. `Terminal => New Terminal` opens `bash (.conda)`, which sources the normal shell startup and then activates `/EvolvedCooperation/.conda`.
2. `Run => Run Without Debugging` uses `.vscode/launch.json` plus `.vscode/run_active_python.py` to inspect the active editor file.
3. If the active file lives inside a Python package in the repo, the helper runs it with module semantics (`runpy.run_module(...)`), which matches `python -m ...` from the repo root and satisfies module-only guards.
4. If the active file is not inside a package, the helper falls back to normal script execution (`runpy.run_path(...)`).
5. The launch config still forces `${workspaceFolder}/.conda/bin/python`, so runs do not depend on whichever interpreter VS Code happened to remember previously.


## Cooperative Hunting Quick Start

The cooperative-hunting ecology model lives in
`ecological_models/cooperative_hunting/`.

- Main runtime: `ecological_models/cooperative_hunting/cooperative_hunting.py`
- Active parameters: `ecological_models/cooperative_hunting/config/cooperative_hunting_config.py`
- Detailed model notes and theory mapping:
  `ecological_models/cooperative_hunting/README.md`

Current mechanics in that model:

- predators carry a heritable continuous hunt investment trait `hunt_investment_trait in [0,1]`
- hunt contribution is `predator_energy * hunt_investment_trait`
- predator cooperation cost is paid directly as
  `predator_cooperation_cost_per_unit * hunt_investment_trait`
- the config file now uses descriptive canonical parameter names, while legacy
  short aliases remain accepted for backward compatibility
- optional plasticity has been removed from the active code path, so the stored
  trait is the value used for hunting and cost

Browser replay preview:

[![Cooperative Hunting](assets/cooperative_hunting/cooperative_hunting_demo_preview.gif)](https://doesburg11.github.io/EvolvedCooperation/cooperative-hunting/)

Click the full-window animation preview to open the GitHub Pages replay viewer.

Project convention for this model:

- run from repo root with `./.conda/bin/python`

Minimal run example:
```bash
./.conda/bin/python -m ecological_models.cooperative_hunting.cooperative_hunting
```

## Cross-Model Synthesis

Taken together, the four current website-facing evolved-cooperation modules do
not support a strong claim that cooperation simply appears by default. They
support a more specific claim: cooperation persists only when the update rules
and ecology give cooperators some protection against immediate exploitation.

A useful near-universal formulation is: cooperation evolves when the benefits
created by cooperation flow back to cooperators, or to copies of the
cooperative rule, strongly enough to outweigh the private cost. In shorthand:
there is no cooperation without feedback.

The `ecological_models/retained_benefit/` module is the repo's most direct attempt to test
that claim in a deliberately abstract form.

Shared pattern across the current models:

1. There must be heritable variation in a cooperative trait or strategy.
2. Interactions must be local enough that cooperative benefits are not spread
   completely at random.
3. Some feedback mechanism must return enough of the cooperative benefit back
   toward cooperators.
4. Reproduction and turnover must allow successful local structures to spread.
5. The private cost of cooperation must stay low enough relative to the
   protected benefit.

The four modules implement that protection in different ways:

- `ecological_models/spatial_altruism/`: local clustering plus void competition and disturbance
  can support altruist-selfish coexistence
- `ecological_models/spatial_prisoners_dilemma/`: conditional reciprocity can outperform pure
  defection, but it still yields coexistence rather than universal cooperation
- `ecological_models/cooperative_hunting/`: costly cooperation can pay when coordinated hunting
  creates real synergy, but the current active baseline is a supported-start
  threshold-synergy case rather than a pure de novo emergence test
- `ecological_models/retained_benefit/`: in a pre-registered sweep (2026-11-22/23; 330 swept runs plus 10
  neutral-control runs), cooperation at b/c = 3 declined without retention and rose to about 0.8 with full
  retention, and at b/c = 8 it rose at every retained fraction; in an exploratory look, where the rise
  starts lines up descriptively with whether a lone helper's own share of its benefit covers its cost, and the design does not separate
  that self-return from benefit to relatives

Mapping the current models onto Nowak's five canonical mechanisms:

| Model | Primary Nowak mechanism | Secondary or adjacent | Not implemented |
| --- | --- | --- | --- |
| `ecological_models/spatial_altruism/` | Network reciprocity | Group-selection-adjacent spatial patch effects | Direct reciprocity, indirect reciprocity, explicit kin selection |
| `ecological_models/spatial_prisoners_dilemma/` | Direct reciprocity and network reciprocity | Local assortment through lattice position | Indirect reciprocity, explicit kin selection, explicit group reproduction |
| `ecological_models/cooperative_hunting/` | Not a clean single Nowak mechanism | Network reciprocity, byproduct mutualism, partner-like ecological feedback | Reputation-based indirect reciprocity, explicit kin selection |
| `ecological_models/retained_benefit/` | Generalized assortment and feedback | Kin-selection-like lineage routing, network reciprocity through local neighborhoods | Memory-based direct reciprocity, reputation-based indirect reciprocity |
| `moran_models/interaction_kernel/` | General engine, not a single mechanism | Kin-weighted routing, network-local routing, mixed help-harm | Mechanism-specific memory and reputation unless added as wrappers |

The five explicit Moran wrappers for Nowak's mechanisms live under `moran_models/nowak_mechanisms/`.
The additional `direct_reciprocity/scaffolds/` packages are direct-reciprocity
scaffold examples rather than pure well-mixed baselines.

For emergence from rarity, the mechanisms differ in fundamentality because they
create positive assortment in different ways. The useful ordering is:

1. **Kin selection** — genetic relatedness can favor helping from the start when
   enough benefit returns to copies of the cooperative rule.
2. **Network reciprocity** — spatial or graph clustering protects cooperative
   neighborhoods.
3. **Group selection** — group boundaries and between-group competition can
   favor cooperative groups despite within-group free riding.
4. **Indirect reciprocity** — reputation can scale cooperation among non-kin,
   but it requires observation, assessment, and memory.
5. **Direct reciprocity** — repeated interaction is strongest as amplification
   and maintenance; pure direct reciprocity has the hardest startup problem.

This is not a claim that kin selection is always the only or largest mechanism
in real systems. It is a claim about de novo emergence: kin, network, and group
mechanisms supply assortment earlier, while indirect and direct reciprocity need
more social-information or partner-history structure before they become reliable.

### 2026-05-08 Moran Emergence Baseline Check

The non-direct Nowak wrappers were tested in isolation with:

```bash
./.conda/bin/python -m moran_models.interaction_kernel.utils.compare_emergence_baselines
```

Stepwise impact:

1. The new utility compares indirect reciprocity, network reciprocity, group
   selection, and kin selection from the same low-start condition.
2. The run used initial mean cooperation trait about `0.119`,
   `B_plus_scale = [0.8, 1.0, 1.2]`, `C_scale = [0.10, 0.20, 0.30]`,
   eight seeds per cell, and 250 steps.
3. Emergence success means final mean trait at least `0.50` and a gain of at
   least `0.05` from the low start.
4. Indirect reciprocity succeeded in all 9 tested cells under the current
   reputation-weighted implementation.
5. Kin selection succeeded fully in 2 cells and partially in 3 more; network
   reciprocity and group selection each succeeded fully in 1 cell and partially
   in 2 more.
6. Network and group selection were strongly cost-thresholded, while kin
   selection retained more intermediate growth at moderate cost.

Artifacts:

- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_summary.csv`
- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_replicates.csv`
- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_summary.txt`

So the strongest repo-level conclusion at this stage is modest:

- the minimal conditions are not one magic parameter, but a bundle of
  assortment, feedback, inheritance, and a favorable cost-benefit ratio
- without such protection, selfish behavior usually wins
- with it, cooperation can persist, spread, or coexist, depending on the
  mechanism
- these models are mechanism-level demonstrations, not a universal law of the
  evolution of cooperation

## Models

### Behaviorally Anchored Model
- **Description:** Integrated population model that gives agents reputation
  sensitivity, norm enforcement, band identity, kin recognition, spouse bonds,
  households, child rearing, spatial awareness, direct-reciprocity bond
  fidelity, and social learning at the same time. The model is now oriented toward a more realistic
  hunter-gatherer starting point rather than a strict abstract Nowak-mechanism
  decomposition.
- **Website counterpart:** the historical framing page is
  <https://humanbehaviorpatterns.org/history-of-human-cooperation-and-competition>.
  That page defines the behaviorally anchored target capacities; this package is
  the canonical Python implementation for the small-scale family/foraging-band
  layer. The model intentionally does not implement later institutional layers
  such as agriculture, states, markets, law, money, writing, or bureaucracy.
  Territorial competition is therefore modeled as soft hunter-gatherer
  avoidance and scarcity-gated displacement, not as fixed property defense.
- **Files:**
	- `behaviorally_anchored_model/behaviorally_anchored_model.py`: core runtime, interaction routing, demographic update, and summary output
	- `behaviorally_anchored_model/config/behaviorally_anchored_config.py`: active runtime parameters and proof scenarios
	- `behaviorally_anchored_model/utils/live_viewer.py`: Pygame scatter viewer for spatial position, trait color, band color, reciprocity bonds, and summary metrics
	- `behaviorally_anchored_model/utils/proof_of_mechanism.py`: scenario proof utility for the integrated model
- **Usage:**
	- Edit parameters in `behaviorally_anchored_model/config/behaviorally_anchored_config.py`
	- Run:
		```bash
		./.conda/bin/python -m behaviorally_anchored_model.behaviorally_anchored_model
		```
	- Run live viewer:
		```bash
		./.conda/bin/python -m behaviorally_anchored_model.utils.live_viewer
		```
- **Current status and change log:** see
  [`behaviorally_anchored_model/README.md`](behaviorally_anchored_model/README.md).

### Spatial Altruism
- **Description:** Patch-based grid simulation of altruism vs selfishness, ported from NetLogo to Python/NumPy.
- **Browser replay preview:**

[![Spatial Altruism](assets/spatial_altruism/spatial_altruism_demo_preview.gif)](https://doesburg11.github.io/EvolvedCooperation/spatial-altruism/)

- **Features:**
	- Each cell can be empty (black), selfish (green), or altruist (pink)
	- Simulates benefit/cost of altruism, fitness, and generational updates
	- Fully vectorized NumPy implementation for fast simulation
	- Pygame UI for interactive exploration
	- Matplotlib plots for population dynamics
	- Grid search for parameter sweeps
	- Sampled browser replay and README GIF preview
- **Files:**
	- `ecological_models/spatial_altruism/altruism_model.py`: Core simulation logic
	- `ecological_models/spatial_altruism/altruism_pygame_ui.py`: Pygame-based interactive UI
	- `ecological_models/spatial_altruism/config/altruism_config.py`: Active runtime configuration
	- `ecological_models/spatial_altruism/config/altruism_website_demo_config.py`: Frozen website replay configuration
	- `ecological_models/spatial_altruism/images/`: Plotting scripts and generated image or Plotly outputs
	- `ecological_models/spatial_altruism/utils/export_github_pages_demo.py`: Website replay and preview GIF exporter
	- `ecological_models/spatial_altruism/utils/altruism_grid_search.py`: Parallel grid search for extended coexistence sweeps
	- `ecological_models/spatial_altruism/data/grid_search_results_extended.csv`: Results from the parallel grid search
- **Usage:**
	- Run core model:
		```bash
		# edit ecological_models/spatial_altruism/config/altruism_config.py first if needed
		./.conda/bin/python -m ecological_models.spatial_altruism.altruism_model
		```
	- Run Pygame UI:
		```bash
		./.conda/bin/python -m ecological_models.spatial_altruism.altruism_pygame_ui
		```
	- Run grid search:
		```bash
		./.conda/bin/python -m ecological_models.spatial_altruism.utils.altruism_grid_search
		```
	- Regenerate website replay bundle:
		```bash
		./.conda/bin/python -m ecological_models.spatial_altruism.utils.export_github_pages_demo
		```
- **Requirements:** `requirements.txt` (Python 3.11); the plotting scripts in `images/` also need
  `requirements-analysis.txt` (pandas, seaborn, plotly, and torch for surface fitting)

### Cooperative Hunting
- **Description:** Spatial predator-prey ecology where predators evolve a
  continuous cooperation trait that affects group hunting success, payoff
  sharing, and private cooperation cost.
- **Files:**
	- `ecological_models/cooperative_hunting/cooperative_hunting.py`: core simulation and runtime entry point
	- `ecological_models/cooperative_hunting/config/cooperative_hunting_config.py`: active runtime parameters
	- `ecological_models/cooperative_hunting/utils/matplot_plotting.py`: Matplotlib plotting helpers for baseline runs
	- `ecological_models/cooperative_hunting/utils/sweep_dual_parameter.py`: parameter sweep tooling
	- `ecological_models/cooperative_hunting/utils/tune_mutual_survival.py`: coexistence tuning utilities
	- `ecological_models/cooperative_hunting/README.md`: detailed interpretation and experiment guide
- **Usage:**
	- Edit parameters in `ecological_models/cooperative_hunting/config/cooperative_hunting_config.py`
	- Run:
		```bash
		./.conda/bin/python -m ecological_models.cooperative_hunting.cooperative_hunting
		```
- **Current status:**
	- uses raw inherited `hunt_investment_trait` directly for hunt effort and cooperation cost
	- supports equal-split or contribution-weighted prey sharing
	- includes headless analysis, pygame live rendering, and sweep/tuning helpers

### Spatial Prisoner's Dilemma
- **Description:** Spatial Prisoner's Dilemma ecology inspired by the
  FLAMEGPU implementation from `zeyus-research/FLAMEGPU2-Prisoners-Dilemma-ABM`.
  Agents interact locally, move when isolated, reproduce into neighboring empty
  cells, and inherit mutable strategies.
- **Relation to the other evolved-cooperation models:**
	- relative to `ecological_models/spatial_altruism/`, this model adds explicit agents, energy budgets, pairwise Prisoner's Dilemma play, movement, and conditional reciprocity; `ecological_models/spatial_altruism/` is the simpler lattice model of altruist versus selfish site competition
	- relative to `ecological_models/cooperative_hunting/`, this model is more game-theoretic and less ecological: it has no prey, grass, hunt coalitions, or continuous cooperation trait
	- taken together, the three models form a progression from local altruist-benefit selection (`ecological_models/spatial_altruism/`), to local reciprocity and inherited response rules (`ecological_models/spatial_prisoners_dilemma/`), to ecological synergy in predator group hunting (`ecological_models/cooperative_hunting/`)
- **Files:**
	- `ecological_models/spatial_prisoners_dilemma/spatial_prisoners_dilemma.py`: core runtime, logging, and summary output
	- `ecological_models/spatial_prisoners_dilemma/config/spatial_prisoners_dilemma_config.py`: active runtime parameters
	- `ecological_models/spatial_prisoners_dilemma/config/spatial_prisoners_dilemma_website_demo_config.py`: frozen website replay configuration
	- `ecological_models/spatial_prisoners_dilemma/utils/matplot_plotting.py`: Matplotlib plotting helpers
	- `ecological_models/spatial_prisoners_dilemma/utils/export_github_pages_demo.py`: website replay exporter
	- `ecological_models/spatial_prisoners_dilemma/README.md`: detailed mechanism and adaptation notes
- **Usage:**
	- Edit parameters in `ecological_models/spatial_prisoners_dilemma/config/spatial_prisoners_dilemma_config.py`
	- Run:
		```bash
		./.conda/bin/python -m ecological_models.spatial_prisoners_dilemma.spatial_prisoners_dilemma
		```
	- Regenerate website replay bundle:
		```bash
		./.conda/bin/python -m ecological_models.spatial_prisoners_dilemma.utils.export_github_pages_demo
		```
- **Current status:**
	- preserves the intended spatial play, movement, reproduction, mutation, and culling logic from the external model family
	- uses smaller CPU-friendly defaults instead of the original CUDA-scale population sizes
	- now exports both JSON run logs for analysis and a sampled website replay bundle from a frozen public config
	- now maps to the `human-cooperation-site` page at `/evolved-cooperation/spatial-prisoners-dilemma/`

### Retained Benefit
- **Description:** Abstract lattice model that tests a general cooperation
  condition: cooperation spreads when enough of the value it creates is routed
  back toward cooperators, or copies of the cooperative rule, to offset its
  private cost.
- **Relation to the other evolved-cooperation models:**
	- compared with `ecological_models/spatial_altruism/`, it replaces binary altruist-versus-selfish site types with a continuous cooperation trait and an explicit benefit-routing split
	- compared with `ecological_models/spatial_prisoners_dilemma/`, it removes repeated-game memory and discrete strategy families so the feedback structure is easier to isolate
	- compared with `ecological_models/cooperative_hunting/`, it removes predator-prey ecology and hunt-coalition mechanics so cooperative synergy is reduced to an abstract routing problem
	- it is therefore the most abstract website-facing module in the repo and the most direct test here of the claim that cooperation requires feedback
- **Files:**
	- `ecological_models/retained_benefit/retained_benefit_model.py`: core runtime, local benefit-routing rule, and summary output
	- `ecological_models/retained_benefit/retained_benefit_pygame_ui.py`: live lattice viewer with cooperation and lineage modes
	- `ecological_models/retained_benefit/config/retained_benefit_config.py`: active runtime parameters
	- `ecological_models/retained_benefit/config/retained_benefit_website_demo_config.py`: frozen website replay configuration
	- `ecological_models/retained_benefit/utils/matplot_plotting.py`: Matplotlib plotting helpers
	- `ecological_models/retained_benefit/utils/export_github_pages_demo.py`: website replay exporter
	- `ecological_models/retained_benefit/README.md`: detailed rationale and model explanation
- **Usage:**
	- Edit parameters in `ecological_models/retained_benefit/config/retained_benefit_config.py`
	- Run:
		```bash
		./.conda/bin/python -m ecological_models.retained_benefit.retained_benefit_model
		```
	- Run live viewer:
		```bash
		./.conda/bin/python -m ecological_models.retained_benefit.retained_benefit_pygame_ui
		```
	- Regenerate website replay bundle:
		```bash
		./.conda/bin/python -m ecological_models.retained_benefit.utils.export_github_pages_demo
		```
- **Current status:**
	- implements continuous cooperation traits plus inherited lineage labels on a spatial lattice
	- treats `retained_benefit_fraction` as the primary abstraction parameter
	- includes a Pygame viewer that can switch between cooperation intensity and lineage structure
	- exports a sampled website replay bundle from a frozen public config
	- writes JSON logs for headless analysis and can show a small Matplotlib summary figure

### Interaction Kernel
- **Description:** General non-website-backed interaction-kernel engine that
  separates trait-dependent production, positive and negative effect routing,
  fitness score formation, local selection, and inheritance.
- **Relation to the other evolved-cooperation models:**
	- relative to `ecological_models/retained_benefit/`, it is broader than retained benefit routing because it supports separate positive and negative kernels
	- relative to `ecological_models/spatial_altruism/`, it keeps the spatial local-selection structure but uses continuous traits and configurable routing kernels
	- relative to `ecological_models/spatial_prisoners_dilemma/`, it has no explicit pairwise game, memory, or strategy family labels unless those are added as mechanism-specific extensions
	- relative to `ecological_models/cooperative_hunting/`, it removes ecological entities and leaves a reusable produced-effect, routed-effect, and selection core
- **Files:**
	- `moran_models/interaction_kernel/interaction_kernel_model.py`: core interaction-kernel runtime and summary output
	- `moran_models/interaction_kernel/kernels.py`: positive and negative routing-kernel builders
	- `moran_models/interaction_kernel/selection.py`: local replacement and inheritance logic
	- `moran_models/interaction_kernel/metrics.py`: per-step summary metrics
	- `moran_models/interaction_kernel/config/interaction_kernel_config.py`: active runtime parameters
	- `moran_models/interaction_kernel/README.md`: detailed kernel description and rename note
- **Usage:**
	- Edit parameters in `moran_models/interaction_kernel/config/interaction_kernel_config.py`
	- Run:
		```bash
		./.conda/bin/python -m moran_models.interaction_kernel.interaction_kernel_model
		```
- **Current status:**
	- keeps the config file as the single source of truth for normal runs
	- uses theory-aligned `h`, `B_plus`, `B_minus`, `K_plus`, `K_minus`, `R_plus`, `R_minus`, `C`, and `W` notation
	- currently supports uniform and kin-weighted positive kernels plus none or uniform negative kernels
	- writes JSON logs for headless analysis
	- is present only in the Python repo for now and does not yet have a matching website page

## Ecological Models vs Moran Models: Feature Comparison

The table below separates the website-facing ecological models from the
Moran-process models used for mechanism-level comparisons.

| Feature | Ecological models (`ecological_models/`) | Moran models (`moran_models/`) |
| --- | --- | --- |
| Core question | What happens when cooperation is embedded in a concrete ecology? | Which cooperation mechanism works under a controlled Moran update rule? |
| Model scale | Scenario-specific systems with their own entities and state variables. | Shared abstract engine plus thin mechanism wrappers. |
| Main entities | Cells, agents, predators, prey, grass, lineages, empty sites, or local game players. | Lattice sites carrying a cooperation trait `h`, lineage or mechanism state, and fitness score `W`. |
| Cooperation representation | Binary strategy, conditional strategy, or continuous ecological investment depending on the model. | Usually one continuous help trait `h`; direct and indirect reciprocity add memory or reputation state. |
| Interaction mechanism | Local games, benefit routing, hunting synergy, movement, predation, disturbance, or ecological turnover. | Produced effects are routed through mechanism-specific kernels or hooks such as kin bias, memory, reputation, network locality, or group copying. |
| Selection and replacement | Model-specific birth, death, movement, predation, reproduction, disturbance, and population caps. | Moran-style local replacement: sites sample parents from neighborhoods using fitness-weighted selection, then inherit with mutation. |
| Role of space | Space is part of the ecology itself: it controls encounters, resources, empty sites, and local expansion. | Space mainly constrains who sends benefits to whom and who competes to replace whom. |
| Feedback pathway | Benefits return through ecological structure such as clusters, prey capture, retained benefit, or repeated local play. | Benefits return through explicit Nowak mechanisms: kin selection, direct reciprocity, indirect reciprocity, network reciprocity, or group selection. |
| Parameter style | Ecological parameters such as cost, benefit, prey energy, synergy, retained fraction, movement, and mortality. | Theory-aligned parameters such as `B_plus`, `C`, kernel mode, relatedness weights, memory decay, reputation bias, and group interval. |
| Best use | Demonstrating rich eco-evolutionary dynamics and generating replayable public examples. | Comparing mechanisms under matched assumptions and testing theory-level abstractions. |
| Outputs | JSON logs, plots, Pygame viewers, sampled browser replay bundles, and GitHub Pages demo routes. | JSON logs, summary statistics, comparison utilities, and Pygame live viewers. |
| Website status | Canonical Python implementations for the public replay-backed evolved-cooperation pages. | Python-side mechanism demos; some have matching public explanation pages, but no repo-level replay export bundle yet. |
| Example modules | `spatial_altruism`, `cooperative_hunting`, `spatial_prisoners_dilemma`, `retained_benefit`. | `interaction_kernel`, `kin_selection`, `direct_reciprocity`, `direct_reciprocity/scaffolds/spatial_clustering`, `direct_reciprocity/scaffolds/continuous_spatial_memory`, `indirect_reciprocity`, `network_reciprocity`, `group_selection`. |

The practical distinction is that ecological models ask whether cooperation can
survive inside a modeled environment, while Moran models ask how a named
cooperation mechanism behaves when the update rule is held mostly constant.

## Installation

Python 3.11. The project normally runs from its local Conda environment (`./.conda/bin/python`, see
[Environments](#environments)). To install the dependencies into another environment:

```bash
pip install -r requirements.txt            # models, viewers and tests (pinned)
pip install -r requirements-analysis.txt   # optional: spatial_altruism plotting/analysis scripts
```

The core versions are pinned because several tests replay committed runs bit for bit. For Pygame
visualization on Conda, you may also need:

```bash
conda install -y -c conda-forge gcc=14.2.0
```

## References
- Original NetLogo models from Uri Wilensky and the EACH unit (Evolution of Altruistic and Cooperative Habits)
- See `ecological_models/spatial_altruism/README.md` for more details
