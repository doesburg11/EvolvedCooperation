# Registration: rebuild of Cohen et al. (2021), copying the partner you interact with

2027-01-01, written before the registered runs. Approved by the user as an exception to the stop on new cooperation
lines, for this rebuild only.

**Paper.** Cohen, Lewin-Epstein, Feldman & Ram (2021), *Non-vertical cultural transmission, assortment and the
evolution of cooperation*, Proc. R. Soc. B 288:20203162.
**Question.** Do the paper's results come out when its model is written again from its equations? This is a replication:
it does not by itself reach a goal level (arises, lasts). The paper starts its lattice with half cooperators.

**Code.** Our own, from the equations. The paper leaves the order of events on the lattice open, so that order follows
the authors' published script. Their script is used only for check R5 and is not copied here (CC BY-SA 4.0).

| Check | What | Bar |
|---|---|---|
| R1 | Result 3.1: which type wins, from the printed thresholds against the recursion itself, 100,000 random settings at least 0.005 from a threshold; the printed mixture (3.1); the two curves of Fig. 3d (stable mixture; outcome depends on the start) | no setting wrong with the completed rule (below); the rule as printed wrong only in the case it leaves out |
| R2 | Result 3.4: in 5,000 random stable mixtures (v = 1), a rare trait for copying one's partner *less* often grows, and for copying the partner *more* often does not. In 200 of them followed for 50,000 generations from 1%, that trait rises and cooperation falls | no setting wrong |
| R3 | Fig. 4a, 4b and S2, each grid cell 50 runs of up to 10,000 generations on 100 x 100 sites, against the values read from the colours of the authors' figure files (`data/authors_maps.json`) | in each map at least 95% of cells within 0.25, and the cost at which cooperation falls through one half within one grid step (0.01; 0.02 in 4b) in at least 90% of the columns where at least one map has one (a column where only one has it is a miss) |
| R4 | Fig. 4c (T_A 0.4, T_B 0.435, c 0.02): both types still present after 10,000 generations | at least 40 of 50 runs |
| R5 | One generation from the same layout in the authors' script and in ours, 8 settings x 3 averages, 2,000 repeats | largest difference below 4 standard errors |

The rebuild passes if all five pass. Each failure is reported as it is; a bug found afterwards is fixed and stated.

Also reported, no bar: which form of threshold a1 is right (the paper prints 1+b-c, one of the authors' notebooks has
1+b+c), and how far the lattice's switch lies from the paper's curve for alpha = 1/8.

**A gap found while writing the tests, before this registration.** Result 3.1 as printed says that when defection is
copied more easily (T_A < T_B), vertical transmission is weak (v < v̂) and c < γ1, a stable mixture follows. The
recursion gives a second possibility there: if also c > γ2 (the denominator of γ2 is negative in this range),
cooperation takes over completely. The authors' figure notebook names this case ("irrelevant for these parameters"), so
it is a shortened summary in the text and not an error in their model. A test on 2,000 random settings showed it in 17;
60,000 more showed 694, all in this one case. R1 is judged with the case added, and the count for the printed rule is
reported.

**Seen beforehand.** The point above; the comparison of R5, run once while testing the code (largest difference 2.3
standard errors); the registered comparison uses new layouts and seeds. Also eight single timing runs of the lattice (up to 2,000 generations, a separate seed), and the authors'
figures.
**Second opinion** (Codex, gpt-6.2-sol): the added case confirmed by its own derivation, no error found in the model; two
weak bars repaired (R3 skipped columns where only one map switches; R5 repeated seeds already seen).

**Predicted chance that the rebuild passes:** about 90% (stated to the user before the work started).
**Duration:** about ten minutes on 28 processes.
