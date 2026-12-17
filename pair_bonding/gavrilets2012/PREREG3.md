# Step 3: does the test of random pairs (arm E) hold when the gene copies are added?

Registered 2026-12-17, before these runs, with the user's approval (step 2 ended at a hard stop). Housekeeping on a rebuild: it
checks a result that the site reports. It does not test cooperation.

**Why.** In step 1 our own test H_choice was met: with random pairs (ω = 0) faithfulness stayed near 0 and provisioning was lower
than with the pairing preference. A trait was then the mean of its two gene copies. The paper's word "additive" fits added copies
too, and step 2 showed that adding them (`sum`) changes the pace a lot. So the result should be checked in that version.

**What was known.** All results of steps 1 and 2, among them arm B with `sum` (mean p 0.785, mean f 0.852) and arm E with averaged
copies (mean p 0.34, mean f 0.06). Arm E with `sum` has never been run.

**Runs.** Arm E as in step 1 (N = 8, ε = 0.05, σ = 1, ω = 0, 250,000 generations, start at 0, seeds 200 to 209), with `sum` as in
[PREREG2.md](PREREG2.md) (mutation effects on [−0.10, 0.10] for averaged copies, which is the same as added copies). Run command:
`./.conda/bin/python -m pair_bonding.gavrilets2012.variants_choice`. About 10 minutes.

**Test: H_choice, unchanged.** Means over the last 10% of each run. Met if at least 8 of 10 seeds have mean f below 0.25 **and** the
mean p of arm E (over seeds) is at least 0.20 below that of arm B, here arm B with `sum` from step 2.

**Reported, not tested:** mean p and f per seed, the number of ranks that provide at the end, the paired male's share of the offspring, and
the highest f in each run.

**What the outcomes will mean.** Met: both versions pass the bars of H_choice at this one setting; it does not show that the size of the
effect is the same, or that other settings agree. Not met: the runs with added copies miss at least one of the two bars, and the site says
which; that is not proof that the effect is absent there. Either way step 1's verdicts stay, and the test remains our own addition, in a
rebuild whose pace differs from the paper in both versions.

**Prediction:** met, about 85%, a judgment about both bars together. Low faithfulness: in the paper's local analysis (small p, little
variation) faithfulness does not rise from near 0 when ω = 0, with either version; the risk is that larger mutations let f drift higher.
Provisioning gap: it was 0.44 with averaged copies, against a bar of 0.20, and arm B hardly differs between the versions (mean p 0.78 and
0.785); the risk is that the weak males, which provide without the preference too, do so more when traits can change faster. Chance that it brings level 1 (cooperation spreading from rare) or
level 2 (common cooperation resisting cheaters) closer: about 0%.

**Hard stop after these 10 runs.**

**Review before the runs (Codex, gpt-6.1-sol medium).** No bugs; settings, comparison and test follow this text and step 1. Changed after
it: the meaning of both outcomes and the reason for the prediction were stated too strongly, and tests were added at the edges of the bars.
