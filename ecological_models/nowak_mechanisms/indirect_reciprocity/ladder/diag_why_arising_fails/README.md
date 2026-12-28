# Diagnostic: why arising fails (2026-12-26)

Not a rung: a short probe of the worlds of rungs 17c, 19a, 19b and 20a, each called through its own rung's settings, with
no model changed. Asked for by the user on 2026-12-26. The write-up, with method, tables, predictions and reading, is
in PredPreyGrass [`research_notes/why_arising_fails/README.md`](https://github.com/doesburg11/PredPreyGrass/blob/main/research_notes/why_arising_fails/README.md).

**Closed 2026-12-26** at the user's request (reopened 2026-12-27 for sets `copy` and `copyx`, and 2026-12-28 for the read-only set `mech` and the sets `pre` and `rate`, below; copying route closed 2026-12-28) (conclusion in the note): in rung 17c's world helping arose from none only
where like sat next to like (established runs 75, 43, 16, 1, 0 of 200 at neighbour relatedness 0.46, 0.35, 0.27, 0.14,
0.05 or less; a trait-matched swap kept it at 80) and standing worked (shuffled control: no first rise).

**Method.**
- A world of defectors (1,000 states, mutation off) gets help genes drawn from 0 to 0.2, all strict.
- Then 400 states with mutation off and no immigrants.
- The change of the mean help gene, divided by its starting variance (grad, 0 with no selection), measures selection on
  weak help. It is recorded with the relatedness of neighbours on the help gene and the founder lineages left.
- 200 runs per world and arm.

**Result.**
- Weak help was neutral or favoured only where neighbours were related at about 0.45: rung 17c +2.5 / +5.1 (T / X), rung
  19b +3.7 / +10.3, rung 20a at pdisp 0 about neutral.
- It was selected against where they were not: rung 19a's chase economy −22 / −24 at r 0.12, also with rung 17c's help
  step; rung 20a at pdisp 0.25 −6 to −8.
- In rung 17c's world, changing only newborn placement (pdisp 0.5 and 1.0) lowered r to 0.12 and about 0. grad went to
  about −5 and −9 in both arms, as predicted before the run.
- Keeping or shuffling standing changed grad less than relatedness did, in both directions (gaps up to 4.7 SE).
- Not a rare-invader test: every individual gets a weak gene, and helping is not followed from none.

**Stronger help (set `bands`, asked for by the user 2026-12-26).** Rung 17c's world, gene drawn in 0.2-0.4, 0.4-0.6
or 0.6-0.8 (same width). grad T / X: +5.3 / +1.5, +12.2 / −20.3, +15.6 / −23.6 (gaps 2.3, 28 and 48 SE), at relatedness
0.43-0.10. In the two bands from 0.4, more help was favoured with standing intact and strongly selected against with it
shuffled; in the two lowest bands the gap was within 3 SE. All three predictions written before the run were met.
Everyone starts with a gene in the band, and help level, population size and relatedness change together across the
bands, so this shows in which bands standing mattered, not why, nor how helping gets there from rare.

**Strong help with newborns placed at random (set `nokin`, asked for by the user 2026-12-26).** The 0.4-0.6 band in rung 17c's world
with every newborn on a random empty cell (pdisp 1.0, relatedness about 0), against pdisp 0 in the same batch. grad T / X:
pdisp 0 +10.8 / −19.9 (matches set `bands`); pdisp 1.0 −7.0 / −24.1 (gap 14 SE). With newborns placed at random,
more help was selected against with standing intact too, though much less than with it shuffled. Placement also changes
neighbour counts and population size, so this is not a clean test of whether relatives are needed. Predictions written
before: T above 0 at pdisp 1.0 ~55%, not met; X below 0 ~85%, met; T above X by 3 SE ~75%, met.

**Relatedness with neighbour counts nearly held (set `swap`, asked for by the user 2026-12-26).** `model_swap.py` is rung 20a's
model with one parameter, pswap (0: identical to rung 20a's, tested): after newborns are placed beside the parent, each
exchanges cells, with probability pswap, with a random other individual, so the occupied cells stay the same and only
who sits next to whom is mixed. Rung 17c's world, bands 0-0.2 and 0.4-0.6, pswap 0 and 1.0. With the swap, relatedness
fell from 0.46 / 0.34 to about 0 while mean neighbour counts and population stayed within 6%; grad T / X went from
+4.4 / +4.1 to −7.9 / −8.9 (weak band) and from +9.8 / −20.4 to −5.2 / −24.3 (strong band), the same signs as with
random placement. All four predictions written before the run were met. The reversal came with only small changes in
mean neighbour counts and population (up to 6% lower in the strong band), so a large part for them seems unlikely, but it
is not excluded; the swap also moves individuals relative to food and changes whom they meet, so it is not a pure change
of relatedness.

**From none with neighbourhoods mixed (`emerge_swap.py`, asked for by the user 2026-12-26).** Rung 17c's own
runs (all defectors at the start, mutation on, immigrant defectors, standing intact, seeds 2000-2199) with every
newborn's cell swapped, to state 160,000. Reference: rung 17c's stored T runs, truncated there; 20 of them rerun without
the swap matched bit for bit. Established: 0 of 200 with the swap against 75 of 200 (first rises 1 against 107; Fisher
p ≈ 1e-26; paired McNemar p ≈ 5e-23). Population about 96, as in the 10 rerun reference seeds in which helping was not
established (95-103). All three predictions written before the run were met. In this world, with standing intact,
helping did not become established from none by state 160,000 once neighbourhoods were mixed (one run had a first rise
and fell back); the swap also moves individuals relative to food and changes whom they meet, so relatedness is not
separated from those changes. 11.5 CPU-hours;
run as systemd unit `ir_emerge_swap`; analysis `analyse_emerge.py`.

**From none with a share of newborns mixed (`emerge_swap.py` set `dose`, asked for by the user 2026-12-26).** The same
runs with the swap applied to a share 0.25, 0.5 or 0.75 of newborns (200 runs each). Neighbour relatedness at those
shares (probe set `swapdose`, weak band, arm T): 0.14, 0.05, 0.01 (0.46 unmixed, -0.01 fully mixed). Established by
160,000: 1, 0 and 0 of 200 (first rises 7, 2, 1), against rung 17c's 75; paired McNemar p ≈ 2e-21 to 5e-23; no run died
out, population about 96-97. Predictions written before: established not increasing with the share ~75% met; at least
20 at a quarter ~55% not met (1); at most 10 at half ~60% met; the count below half of 17c's at relatedness 0.2-0.4
~50% not resolved (the crossing lies between 0.14 and 0.46, which the shares did not sample). In this world, with
standing intact, a quarter of newborns mixed was associated with helping almost never becoming established from none;
the swap's other changes (position relative to food, whom one meets) are not separated. 28.8 CPU-hours; systemd unit
`ir_emerge_swap_dose`; analysis `analyse_dose.py` (validity, McNemar, prediction verdicts).

**From none with 5% and 10% of newborns mixed (`emerge_swap.py` set `fine`, asked for by the user 2026-12-26).** The same
runs at shares 0.05 and 0.1 (200 each); neighbour relatedness there (probe set `swapfine`): 0.35 and 0.27. Established by
160,000: 43 and 16 of 200 (first rises 61, 29), against 75 unmixed (paired McNemar p ≈ 0.0007 and 6e-12); no run died
out. All five predictions written before (commit 7d9b5b5) were met, including that the count first falls below half of
rung 17c's between shares whose relatedness both lie in 0.2-0.4 (it did, between 0.35 and 0.27). The full curve
(established against relatedness): 75 at 0.46, 43 at 0.35, 16 at 0.27, 1 at 0.14, 0 below. The probe still favoured weak
help at 0.05 and 0.1, so a positive gradient among weak helpers did not by itself predict establishment. The swap's other
changes are not separated. 26.8 CPU-hours; systemd unit `ir_emerge_swap_fine`; analysis `analyse_fine.py`.

**Matched swap (`emerge_swap.py` set `match`, `model_swap.py` `swapmatch`, asked for by the user 2026-12-26).** To
separate relatedness from the swap's other changes, every newborn trades cells with the individual most like it (same
strategy, nearest genes; a newborn whose strategy no one else holds does not trade). Swap counters (no random draws):
individuals moved about as far as with the random swap (mean 5.9 against 6.0 cells, 1.39 against 1.24 moved per
newborn), no cell's strategy changed (random swap 0.26%), and the gene map changed about 1,400 times less. Established
by 160,000: 80 of 200, against 75 without a swap (paired McNemar p ≈ 0.68) and 0 with the random swap (p ≈ 2e-24);
first rises 109; no run died out. Valid: the random swap rerun with counters (S1c, seeds 2000-2019) reproduced the
stored runs exactly. Probe set `swapmatch`: relatedness 0.46, weak help favoured (+2.6 ± 1.2). Registered (commit
4f2e3c6, after a Codex review of the design): three of four predictions met ("fewer than rung 17c" not met), reading
band "38 or more": arising largely kept. In this world the loss under the random swap was associated with mixing
strategies and genes over the cells, and moving individuals while largely keeping that map did not produce it; the matched swap does not reproduce every other
change (who moves with whom). 22.1 CPU-hours; systemd unit `ir_emerge_swap_match`; analysis `analyse_match.py`.

**Copying a neighbour's genes with newborns mixed (`emerge_swap.py` set `copy`, `model_swap.py` `imit_neutral`, asked for
by the user 2026-12-27, reopening the probe for this set).** Every arm has S1's swap of every newborn (0 of 200
established). After each state's movement each individual, with probability p, copies the genes of a random occupied Moore
neighbour: neutral at p 0.25, 0.5, 1.0 (C0.25, C0.5, C1); C1 with standing shuffled (C1X); or by rung 17b's rule, only a
neighbour with more energy, at p 1.0 (E1). Gate: S1 rerun on 20 seeds equalled the stored rows. Established by 160,000:
C0.25 0, C0.5 0, C1 0, C1X 0, E1 35 of 200 (E1 against S1, paired McNemar p ≈ 6e-11, not registered; first rises 115;
74 with the gene at half or more at the end). Probe set `copy`: relatedness 0.15, 0.22, 0.05, 0.04, 0.07; grad -5.9, -12.8,
-16.9, -18.3, +13.1 (S1 -7.9; rung 17c +4.4). Predictions written before (commit f22aee9): 1 of 6 met (C1X at most 2);
E1 at most 5 (~85%) was not met. Registered reading of C1: no detectable improvement over S1. Neutral copying did not stand
in for descent; copying by energy was associated with partial arising at low relatedness in the probe (not measured
during the runs); whether it needs standing was not tested. 52.7 CPU-hours; systemd units `ir-copy-emerge`, `ir-copy-probe`; analysis
`analyse_copy.py`, output `data/emerge_swap_copy_analysis.json`. Write-up: PredPreyGrass note section 3i.

**Copying the richer neighbour with standing shuffled (`emerge_swap.py` set `copyx`, asked for by the user 2026-12-27).**
E1 with standing shuffled (E1X, 200 seeds); E1 rerun (E1v) and rung 17c's runs (S0r, 20 seeds) with relatedness of
neighbours recorded every 200 states during the runs; both reruns equalled the stored runs (gate). Established: E1X 0 of
200 (no first rise; help gene at most 0.425), against E1's 35 (paired McNemar p ≈ 6e-11). Relatedness while
helping was rare (mean gene below 0.2): E1 0.08 (0.06 in its established runs), E1X 0.08, rung 17c 0.44. Probe set
`copyx`: weak help favoured with standing intact and shuffled (+13.9 / +12.5). Predictions written before (commit
1dd0800): 4 of 6 met (not met: E1's rare-phase relatedness at least 0.30; probe with standing shuffled below 0).
Registered reading: establishment was strongly reduced when standing was shuffled. In this world arising from none by
copying the richer neighbour went with low sampled relatedness (about 0.08) and was seen only with standing intact. 27.5
CPU-hours; systemd units `ir-copyx-emerge`, `ir-copyx-probe`; analysis `analyse_copyx.py`, output
`data/emerge_swap_copyx_analysis.json`. Write-up: PredPreyGrass note section 3j.

**Measuring the lumpy-births candidate (`measure_copy.py` set `mech`, asked for by the user 2026-12-28).** Read only:
three model functions wrapped inside each worker (no draw added) to record food, store, births, energy kept and copies
in replays of probe set `copyx` (T and X, 200 seeds each) and of the 200 E1X runs; the replays equalled every stored
row, and the measurement invariants held (gate passed). Probe, standing shuffled: about 21% of fed individuals lost
a birth to net help; among the fed, per unit of help gene, the chance of losing a birth rose by 1.25 (SE 0.03) and the
energy kept after births by 5.5 (SE 0.1). Change in the mean gene, in the probe's gradient units: births channel -5.1
(SE 1.0), copy channel +17.7 (SE 0.9), summed over all 400 states (the probe's gradient, from the last 10 states, is +12.5); 62% of the copy channel came from copies credited to
sources that had lost a birth to net help that state (attribution rule in the docstring; 21% of the channel from
copies with more than one matching source). Standing intact: the same pattern (-5.3, +19.1, 60%). E1X while helping
was rare: the same signs (lost slope 0.83, kept 3.5; copy channel +2.0 against births -0.5 per run); while rising
(mean gene 0.2-0.9, in E1X about 0.2-0.43), copy +2.2 and births -2.2 per run. The free-space cap never bound. All six
predictions met (commit 4e16a95). Reading as registered: consistent with the candidate carrying much of the copy
channel, under the attribution rule. 12.1 CPU-hours; systemd unit `measure-copy`; analysis `analyse_mech.py`, output
`data/measure_copy.json`, `data/measure_copy_analysis.json`. Write-up: PredPreyGrass note section 3l.

**Copying that compares the store before births (`emerge_swap.py` set `pre`, asked for by the user 2026-12-28).** The
intervention named by set `mech`: a new option `imit_sig` in `model_swap.py` (off by default) makes the copy rule compare
the store before births ("pre": a birth weighs 0 in the signal instead of -4) or this state's income ("income").
Registered before the run (commit 21ee9ca). Gates passed (E1 rerun on 20 seeds and the copyx probe rerun equal to the
stored rows). From no helping, of 200 runs: P1 ("pre", p 1.0) 13 established, P0.25 ("pre", p 0.25) 0, I0.25
("income", p 0.25) 0, against E1's 35 (McNemar p ≈ 0.0009, 6e-11, 6e-11). Copies per individual-state over whole runs:
E1 0.13, P1 0.23, P0.25 0.055, I0.25 0.053 (the registration's 0.05 for E1 was wrong; the 4,000-state timing check that
set p 0.25 matched, the whole runs did not). Probe, standing shuffled: gradient +3.4 (P1), -5.5 (P0.25), -6.1 (I0.25)
against +12.5; standing intact -0.4, -1.6, -4.9 against +13.9. Seven of eight predictions met (P1 at most 10 not met).
Reading as registered: reduced in both arms (not the strong band). Consistent with route b being sensitive, in this world,
to the copy signal and the copy rate that changed with it; their separate parts (and those of carried energy and
ranking) were not identified. 31.9 CPU-hours; systemd units `ir-pre-emerge`, `ir-pre-probe`; analysis `analyse_pre.py`, output
`data/emerge_swap_pre_analysis.json`. Write-up: PredPreyGrass note section 3m.

**The two copy signals at each other's copy rates (`emerge_swap.py` set `rate`, asked for by the user 2026-12-28).**
Only p changed; p chosen from a calibration on seeds 2200-2219 inside the same job (registered before the run, commit
a164bf9). Old signal at p 0.56 (rate 0.057, target 0.055): 2 of 200 established, against 0 for the new signal at
p 0.25 (p = 0.5). New signal at p 0.57 (rate 0.128, target 0.127): 2 of 200, against E1's 35 (34 vs 1, p ≈ 2e-9).
Five of seven predictions met. Reading as registered: split (low-rate pair no difference shown, near a floor;
high-rate pair difference persisted). At similar aggregate copy rates the old signal gave far more establishment,
consistent with the copy signal mattering beyond the aggregate rate; under both signals establishment rose steeply as
p increased. Timing of copying, who copies whom and the direct effect of p are not matched. 25.1 CPU-hours; systemd
unit `ir-rate-emerge`; analysis `analyse_rate.py` (with `tests/test_analyse_rate.py`), output
`data/emerge_swap_rate.jsonl`, `data/emerge_swap_rate.json`, `data/emerge_swap_rate_analysis.json`. Write-up:
PredPreyGrass note section 3n.

**Copying route closed (2026-12-28, at the user's request, no further runs).** Across sets `copy`, `copyx`, `mech`,
`pre` and `rate`, helping became established from none by copying a richer neighbour (35 of 200), but in this world
that is at most weak, model-specific evidence that helping itself pays: once the copy signal compared the store before
births, it was established in 13 of 200 runs at the highest copy rate tried and in 2 of 200 at the old rule's rate.
Reopening needs the user's approval. Closing paragraph: PredPreyGrass note section 3o.

- `probe.py`: set `base`, output `data/probe.json`; set `dispersal`, output `data/probe_dispersal.json`;
  set `bands`, output `data/probe_bands.json`; set `nokin`, output `data/probe_nokin.json`;
  set `swap`, output `data/probe_swap.json`; set `swapdose`, output `data/probe_swapdose.json`; set `swapfine`, output `data/probe_swapfine.json`; set `swapmatch`, output `data/probe_swapmatch.json`; set `copy`, output `data/probe_copy.json`; set `copyx`, output `data/probe_copyx.json`. Set `pre`, output `data/probe_pre.json`.
- `model_swap.py`: copy of `../rung20a_team_hunt/model.py` with pswap.
- `emerge_swap.py` (rung 17c's run_block copied, with `model_swap.py`): output `data/emerge_swap.jsonl`,
  `data/emerge_swap.json`; `analyse_emerge.py`: validity and paired test, output `data/emerge_swap_analysis.json`; set `dose`: output `data/emerge_swap_dose.jsonl`, `data/emerge_swap_dose.json`;
  `analyse_dose.py`, output `data/emerge_swap_dose_analysis.json`; set `fine`: output `data/emerge_swap_fine.jsonl`,
  `data/emerge_swap_fine.json`; `analyse_fine.py`, output `data/emerge_swap_fine_analysis.json`; set `match`: output
  `data/emerge_swap_match.jsonl`, `data/emerge_swap_match.json`; `analyse_match.py`, output
  `data/emerge_swap_match_analysis.json`; set `copy`: output `data/emerge_swap_copy.jsonl`, `data/emerge_swap_copy.json`; `analyse_copy.py`, output `data/emerge_swap_copy_analysis.json`; set `copyx`: output `data/emerge_swap_copyx.jsonl`, `data/emerge_swap_copyx.json`; `analyse_copyx.py`, output `data/emerge_swap_copyx_analysis.json`. Set `pre`: output `data/emerge_swap_pre.jsonl`, `data/emerge_swap_pre.json`; `analyse_pre.py` (with `tests/test_analyse_pre.py`), output `data/emerge_swap_pre_analysis.json`.
- `tests/test_analyse_dose.py` (1 test, the bracket verdict) and `tests/test_probe.py` (10 tests) and `tests/test_emerge_swap.py` (4 tests: identity with rung 17c's run_block and stored run, the swap runs, the definitions) and `tests/test_model_swap.py` (9 tests: identity with rung 20a at pswap 0, reproducibility, validation, direct tests of `swap_cells`).
- `measure_copy.py` (set `mech`, read-only wrappers) with `tests/test_measure_copy.py` (4 tests: wrapped runs identical, burn-in not recorded, slopes, phase accounting); `analyse_mech.py`.
- `data/codex_review.txt` (full review), `data/codex_rereview.txt` (targeted re-review). Set `pre`: `data/codex_review_pre_design.txt`, `data/codex_rereview_pre_design.txt`, `data/codex_review_pre_results.txt`. Set `rate`: `data/codex_review_rate_design.txt`, `data/codex_rereview_rate_design.txt`, `data/codex_review_rate_results.txt`.

Run: `PYTHONPATH=. .conda/bin/python -m ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.diag_why_arising_fails.probe 28 base`
(then `... 28 dispersal`, `... 28 bands`, `... 28 nokin`, `... 28 swap`, `... 28 swapdose`); `... diag_why_arising_fails.emerge_swap 28` (about 25 minutes) then `... analyse_emerge`;
`... emerge_swap 28 dose` (about 65 minutes) then `... analyse_dose`; `... probe 28 swapfine`, `... emerge_swap 28 fine` (about 60 minutes) then `... analyse_fine`; `... probe 28 swapmatch`, `... emerge_swap 28 match` (about 55 minutes) then `... analyse_match`; about 2 minutes each on 28 cores.
