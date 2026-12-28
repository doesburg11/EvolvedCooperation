"""Diagnostic copy for diag_why_arising_fails (set "swap"): rung 20a's model (copied, ladder/rung20a_team_hunt/model.py)
with one parameter, pswap (default 0.0: every path is rung 20a's and no random number is drawn for it, tested). With
pswap > 0, after all newborns of a state are placed by rung 20a's rule, each newborn in placement order, with
probability pswap, exchanges cells with an individual drawn uniformly from all others alive in the new state (survivor
or newborn). The set of occupied cells is unchanged (so are neighbour counts and the food stock on cells); who sits
next to whom is mixed, lowering the relatedness of neighbours without moving any cell's occupancy.

Second parameter, swapmatch (default False; set "match", added 2026-12-26): with swapmatch and pswap > 0 (genes on), the
partner of each swapping newborn is not drawn from all others but from those most like it: same strategy block (ALLC,
DISC, ALLD) and, among them, the smallest squared distance in the two genes (G, Bg), ties drawn uniformly; the newborn's
genes are its parent's before mutation. If no other individual shares its block the newborn does not swap. So the
individuals (energy, standing, the views others hold of them, their own views, age) move as with the random swap, while
the map of strategies and genes over the cells stays nearly as it was: the relatedness of neighbours on the traits is
kept, the other changes of the swap are not.

Third parameter, imit_neutral (default False; set "copy", added 2026-12-27): with imit_p > 0 (rung 17b's lifetime
imitation, carried in this model), the individual copies the genes (G, Bg) of the randomly chosen occupied Moore
neighbour whatever its energy, with no second random draw (rung 17b's rule copies only a neighbour with more carried
energy, with probability min(1, d / kappa)). Copying runs after the whole spatial step, so after any swap: a newborn
moved by the swap copies a neighbour of its new cell. Only the genes are copied; strategy labels, standing, views and
energy are not.

Fourth parameter, imit_sig (default "post"; set "pre", added 2026-12-28): with imit_p > 0 and rung 17b's energy rule
(not imit_neutral), the energy compared by the copy step for each survivor is
  "post"    rung 17b's: the energy it keeps after paying kappa per funded birth (Epost = Erep - kappa * funded);
  "pre"     its store before births (Erep, after play: food + lam * carried energy + help received - help paid), so a
            funded birth weighs 0 in the signal instead of -kappa; energy kept from earlier states still enters through
            lam * carried energy;
  "income"  what it gained in this state: Erep - lam * carried energy (food + help received - help paid), so neither
            births nor energy kept from earlier states enter the signal.
Newborns compare 0 in every case. Nothing else changes and no random number is added (the same draws, other
comparisons).

Rung 20a's docstring follows.

Rung 20a (PREREGISTRATION.md in ../rung20a_team_hunt): rung 17i's model (copied) with team hunting in place of dyadic help
(team=None: every path is rung 17i's; no random number is drawn for it) and dispersal of newborns (pdisp = 0.0: rung
17i's placement, no random number drawn).

Team hunting (team = (tn, th, ta, tV, tc, tph), needs genes and share, not moved, rcost 0). Play has k rounds; in each
round the individuals are taken in a random order and each leads a hunt with probability tph. The leader's candidates
are the occupants of its 8 neighbouring cells, in a random order; they are taken one by one until the team holds tn
members (leader included) or the candidates run out. With choice (arms TEST and SHUFFLED) the leader consults with
probability q a view of the candidate: its own (TEST) or that of a random other individual (SHUFFLED, as rung 17i's
z); a candidate seen in bad standing is accepted with probability Bg[leader] and otherwise turned away (no cost, no
lost turn; a turned-away candidate is not observed and nobody's standing changes). Arm NOCHOICE accepts every
candidate (no consultation). Each member intends to work with probability G[member]; an intending member whose store
holds less than tc / k is unable; otherwise the work fails with probability e (rung 17i's execution error). A member
who works pays tc / k from its store. The hunt succeeds with probability P(w) = w^ta / (w^ta + th^ta), w the number
of workers (P(0) = 0); on success tV / k is divided equally among the members. Standing: every occupant of the
leader's 3 x 3 block (leader included) other than the member observes each member with probability o, sees "worked"
or "did not work" (flipped with probability a) and sets its view of the member good or bad. net is kept as k times
the store change, so rung 17i's energy check holds. t_row (NTM columns) records the hunts.

Relatedness (t_row): for each leader with at least one candidate, its G and the mean G of its candidates (all occupied
neighbours, before choice) and of its accepted team-mates; the regression slope of the latter on the former over a
state is the relatedness at the hunt (assortment on the work gene). With tc = tV = 0 the gene is neutral (calibration).

Dispersal: each newborn is placed, with probability pdisp, on an empty cell drawn uniformly (tier 3) instead of rung
17i's rings around the parent.

Rung 17i's docstring follows.

Rung 17i (PREREGISTRATION.md in ../rung17i_refusal_matched_drain): rung 17h's model (copied) with one parameter, rmode (default 0: every
path is rung 17h's, tested). rmode = 1 (the matched-drain control): the charge rcost * c / k falls on every meeting in
which the donor consulted and saw the receiver in bad standing, whether it then helps, refuses or is unable, and whatever
its genes; refusing therefore still saves the cost of helping, while the energy taken is about that of rmode 0 at
rcost 1 when helping is established. Payment, debt, loss and write-off as rung 17h; mvhist column 4 counts charged
meetings. No random number is drawn for the charge. Rung 17h's docstring follows.

Rung 17h (PREREGISTRATION.md in ../rung17h_refusal_debt): rung 17g's model (copied) with the unpaid part of a refusal charge
carried as a debt (only when rcost > 0; with rcost = 0 every path is rung 17g's, tested, and no random number is drawn).
A refuser whose store holds less than the charge pays what it holds; the rest is added to its debt. A debt is paid from
the debtor's store as soon as it holds any: at the start of each state (its store then is food + lam * carried
energy) and whenever it receives help (b / k). Each payment is min(store, debt): store -= x, net -= k x (energy account
exact). A debt is lost when the debtor dies (starved or not among the survivors), and what is still owed at the end of a
run_sp call (an arrival of a newcomer every 200 states, the run's end) is written off; both count as unpaid. mvhist
(NMV = 9): due, unpaid (lost + written off), paid by g >= 0.5, paid by g < 0.5, charged refusals, payers at the charge,
paid later from debt, lost at death, written off.

Rung 17g's docstring follows.

Rung 17g (PREREGISTRATION.md in ../rung17g_refusal_cost): a copy of ../rung17f_partial_charge/model.py with one parameter, rcost
(default 0.0: every path is rung 17f's exactly, tested; no random number is drawn for it). rcost > 0 (needs genes and
share, not moved): a refusal by standing costs the refuser rcost * c / k from its store (and k times that from net, as
the help it withheld would have). A refusal by standing is a decision that standing changed: the donor consulted, saw
the receiver in bad standing, and did not intend to help, although with the same draw it would have helped a receiver
in good standing (Bg[i] <= help_u < G[i]). Defectors (G low) are therefore never charged; at rcost = 1 strictness saves
the refuser nothing. If the store holds less, the rest is unpaid. mvhist columns are reused: due, unpaid, paid by
g >= 0.5, paid by g < 0.5, charged refusals, payers (refusers who paid something). Rung 17f's docstring follows.

Rung 17f (PREREGISTRATION.md in ../rung17f_partial_charge): a copy of ../rung17e_moved_benefit/model.py with one parameter, cfrac
(default 1.0: rung 17e exactly, tested): the share of the created energy (b - c) / k that is collected from bystanders
after each act of help when moved is True; d = cfrac * (b - c) / k. cfrac must lie in [0, 1]. Rung 17e's docstring follows.

Rung 17e (../rung17e_moved_benefit/PREREGISTRATION.md): a copy of ../level2_lasts/model.py with one flag, moved (default False:
every path is the original's exactly, tested). moved = True (needs share): after each act of help, which as before takes
c / k from the helper's store and adds b / k to the receiver's, the amount d = (b - c) / k is collected from bystanders:
individuals other than helper and receiver, drawn uniformly without replacement from the model's single random stream
(rejection draws of an index in [0, n) that is neither helper, receiver nor already drawn; after 4n rejected draws, the
remaining candidates are taken in an order drawn by a Fisher-Yates pass: the same distribution). Each payer gives
min(its store, what remains of d) at once (store -= x, net -= k x, so check_energy_share stays exact); collection stops
when d is paid or no candidate is left; the rest is unpaid. mvhist (gens x NMV, returned last by run_sp): due, unpaid,
paid by payers with g >= 0.5, paid by payers with g < 0.5, charged acts, payers. check_payment verifies every act.

Level-2 ("lasts") test of rung 17a2's model (../../../../level2_lasts_ir/README.md): a copy of
level3_markers/model.py whose run_sp also accepts init = (na, nc, VT, Ecar, pos, grid, stock, G, Bg), a saved state
(as returned with return_state), and reseed. With init None and reseed True every path is level3_markers' exactly
(test). With init: no start draws; the first transition is not a first generation (no view reset, gen1 False), so a
run continued from a returned state equals the uninterrupted run when reseed is False (test).

Level-3 test, Part B (../../../../level3_arises/README.md): rung 17b's model (copy of rung17b_imitation/model.py)
with one flag, markers (default False = rung 17b exactly): the ALLC label block starts with genes (0, 0); and a
calibration flag disc_defect (the DISC block also starts as defectors).

Rung 17b (rung17b_imitation/PREREGISTRATION.md): rung 17a2's model with LIFETIME IMITATION (flag imit_p, default 0).
imit_p = 0: rung 17a2 exactly (no snapshot, no draws). imit_p > 0 (genes on, space): at the end of every live
transition, after rung 17a2's whole spatial step and before the new gene state is recorded, imitate() takes a snapshot
of all genes and, for each living individual i in ascending index: random() u1, stop if u1 >= imit_p; list the
occupied Moore neighbour cells in neighbours() order, stop if none; randint(0, k) picks j; d = E_j - E_i (carried
energy of the new step); if d > 0, random() u2 and copy (g, b) of the snapshot's j if u2 < min(1, d / scale), scale =
kappa. imhist (gens x 2): attempts (u1 < imit_p) and copies; check_imitation verifies 0 <= copies <= attempts <= n and
that non-copiers keep their genes and copiers hold a snapshot pair of an occupied neighbour. run_sp returns rung 17a2's
tuple, then imhist.

Rung 17a2 (rung17a2_random_placement/PREREGISTRATION.md): rung 17a's model with a flag rand_place. rand_place =
False is rung 17a exactly. rand_place = True: after the layout and survivor cells, the offspring indices (ascending t)
are shuffled by one Fisher-Yates pass (no draw when m <= 1; check_place_order verifies a permutation) and placed in
that order; gene inheritance and mutation stay in ascending t.

Rung 17a (rung17a_evolving_help/PREREGISTRATION.md): rung 16a's model with EVOLVING HELP PROBABILITIES.

Copy of rung16_prey_catches/model.py; every rung-16a function keeps its behaviour when genes = False (run identical to
rung 16a's). genes = True: each individual carries g (help chance towards a recipient seen as good, or when not
consulting) and b (towards one seen as bad). Per encounter after the recipient: consult_u for every donor, z if
shuffled and consulting, help_u, fail_u, masks; intends iff help_u < (b if consulted and the consulted view is bad else
g); inability and errors as rung 16a; encounter_genes applies rung 16a's assessment with the generalized standing
sanity rule. Labels (blocks ALLD, ALLC, DISC) are founder lineages: label mutation is off (mu = 0 to mutate_detail).
Genes travel through the survivor map and the offspring parent map inside spatial_step, at the boundary between
placement and movement, where each offspring (increasing new index) mutates iff random() < mu with normal(0, sigma)
steps for g then b, clipped to [0, 1]. genestate (gens + 1 x 6, NaN from an extinct state): mean g, mean b, shares of
discriminators (g - b >= 0.5), else unconditional (g, b >= 0.5), else defectors (g < 0.5), else other. ghist (gens x 8):
mutants, mutation-eligible births, consultations, refusals (no intention), unable intended helps by former-ALLD donors,
intended helps, helps, execution failures (including unable). run_sp returns rung 16a's tuple (plus the state if requested), then genestate, ghist and the final genes G, Bg (empty
after an extinction).

Rung 16a (rung16_prey_catches/PREREGISTRATION.md): rung 15's model with FOOD AS LARGE CATCHES.

Copy of rung15_energy_death/model.py; every rung-15 function is unchanged. run_sp gains catch: catch = 0 is rung 15's
located food (run identical to rung 15's); catch = S > 0 (share branch): F / S catches land on cells randint(0, K) in
turn, kept (stock S) only if the cell's stock is 0 at that moment, otherwise lost (S units); then every living
individual eats its cell's stock. check_catch verifies the per-cell rule (D = B if B > 0, else S if H > 0, else 0),
the lost count, H summing to F / S, stocks in {0, S}, food = D at the cell, occupied cells 0 and others D after eating.
run_sp returns rung 15's tuple. Rung 15's docstring follows.

Rung 15 (rung15_energy_death/PREREGISTRATION.md): rung 14's model with DEATH BY STARVATION OR BACKGROUND RISK.

Copy of rung14_foraging/model.py; every rung-14 function is unchanged except generation_sp's survivor-count step:
pdeath < 0 is rung 14 (at most floor(n / 2) random survivors among the non-starved; run identical to rung 14's);
pdeath in [0, 1]: no target; per block (ALLD, ALLC, DISC) S_b = Binomial(U_b, 1 - pdeath) (no call when U_b = 0),
identities then by rung 14's unchanged remap (uniform within the block's non-starved). check_starve_bg replaces the
survivor rule by 0 <= S_b <= U_b. fs_row[1] holds U instead of floor(n / 2) in this branch. run_sp returns rung 14's
tuple. Rung 14's docstring follows.

Rung 14 (rung14_foraging/PREREGISTRATION.md): rung 13's model with FORAGING MOVEMENT.

Copy of rung13_food_sharing/model.py; every rung-13 function is unchanged except spatial_step, which gains forage and
the cell stock array: forage = False is rung 13's movement (run identical to rung 13's); forage = True: in the same
Fisher-Yates order each individual steps to an empty neighbouring cell with the most food (row-major candidates
filtered to the maximum, one randint over them). check_forage_move re-enumerates all 8 neighbours before the grid
changes and checks moves and stays; the destination-food total is checked against an independent sum. fghist (gens x
1): total stock at the cells moved to. run_sp returns rung 13's tuple plus fghist. Rung 13's docstring follows.

Rung 13 (rung13_food_sharing/PREREGISTRATION.md): rung 12's model with HELP PAID FROM STORED FOOD.

Copy of rung12_located_food/model.py; every rung-12 function is unchanged. run_sp gains share: share = False is rung
12's run. share = True (needs fcap > 0): the located-food step comes before play; the store S_i = food_i + lam *
carried energy (held in Erep) is updated sequentially at each help (donor -c/k, recipient +b/k); an intending donor
with S < c/k cannot help (its already drawn fail_u is replaced by 0.0, so rung 9's encounter records an execution
failure and observers judge a non-help). After play Erep is the store. check_share_act verifies each act
(independently recomputed intent, inability, help only when affordable, affordable intended helps not suppressed,
exact two-store transfer); check_energy_share verifies Erep = net / k + food + lam * carried within 1e-9 and >= 0.
unhist (gens x 2): unable helps by ALLC and DISC donors. run_sp returns rung 12's tuple plus unhist. Rung 12's
docstring follows.

Rung 12 (rung12_located_food/PREREGISTRATION.md): rung 11's model with FOOD LOCATED ON CELLS.

Copy of rung11_local_observation/model.py; every rung-11 function is unchanged. run_sp gains fcap: fcap = 0 calls rung
11's draw_food / check_food (run identical to rung 11's); fcap > 0 uses located_food: a stock per cell (0 at the
start, at most fcap) persists across generations; at rung 11's food point the F units fall one at a time on cells
randint(0, K) (lost if the cell is at the cap), then every living individual in ascending index eats its cell's whole
stock. check_located verifies D = min(fcap, B + H) per cell, the lost count, food_i = D[pos_i], occupied cells 0 and
the others D after eating, bounds. The stock array is checked unchanged across the transition's remap and spatial
step. fohist (gens x 3): lost, eaten, stock after eating (fcap = 0: 0, F, 0 on active rows). run_sp returns rung 11's
tuple plus fohist. Rung 11's docstring follows.

Rung 11 (rung11_local_observation/PREREGISTRATION.md): rung 10's model with LOCAL OBSERVATION.

Copy of rung10_movement/model.py; every rung-10 function is unchanged. run_sp gains ro (observation radius): ro = 0
calls rung 10's global draw_masks (packed fair bits), so the run is rung 10's run_sp draw for draw; ro = 1 uses
draw_masks_local: candidates are the occupants of the donor's 8 neighbouring cells (row-major) other than the
recipient, each observing iff one random() < o; then rung 10's flip loop and empathy draws in ascending index.
check_observers verifies each completed encounter (observers local, candidates = occupied neighbours - 1).
obshist (gens x 2): candidate observers and observations per generation (ro = 0: n - 2 candidates per encounter).
check_candidates verifies candidates = k * sum_i max(d_i - 1, 0) per generation (ro = 1). run_sp returns rung 10's
tuple plus obshist. Rung 10's docstring follows.

Rung 10 (rung10_movement/PREREGISTRATION.md): rung 9's model with MOVEMENT IN SPACE.

Copy of rung9_free_space/model.py; every rung-9 function is unchanged, so run(..., space=False) is rung 9's run. With
space=True (needs free_space=True), run_sp is used: the K = W x H slots are cells of a wrap-around grid. Encounters:
recipient uniform among the living in the 8 neighbouring cells (row-major enumeration, one randint even if m = 1;
turn skipped with no draws if m = 0). After rung 9's generation_fs and remap draws: mutant choice per source (ALLC,
DISC, ALLD; select_survivors), placement of offspring next to the parent's state-g cell (radius 1, else 2, else any
empty cell), then movement (Fisher-Yates order; each to a random empty Moore neighbour). See PREREGISTRATION.md,
"Frozen order of draws". run_sp returns rung 9's tuple plus sphist (gens x 7: skips ALLC, DISC, ALLD, placement tiers
1/2/3, moves) and asshist (gens // 50 x 5: cooperator-focal and defector-focal mean cooperator share among occupied
neighbours, isolates, cooperator focals, defector focals; state g + 1 = 50, 100, ...). Rung 9's docstring follows.

Rung 9 (rung9_free_space/PREREGISTRATION.md): rung 8's model with BIRTHS INTO FREE SPACE.

Copy of rung8_starvation/model.py; every rung-8 function is unchanged, so run(..., free_space=False) is rung 8's run.
With free_space=True, run_fs is used: K = n slots (capacity), the living population n(g) varies. One transition per
Python step (generation_fs, then remap_fs), with every per-individual array sized exactly n(g): there are no dead
slots, so no sentinel is needed. Transition: play -> food (F units to random living individuals) -> energy ->
starvation flags -> survivors (target T = n // 2, drawn among the non-starved as rung 8, all non-starved if U <= T)
-> budgets max(0, floor(E / kappa)) -> births n_rep = min(K - S, sum B) by the budgeted parent draw (never unfunded)
-> mutation -> remap into n(g + 1) = S + n_rep slots. If n(g + 1) < 3 the run is extinct at state g + 1: counts from
then on 0, no further transitions (no draws), later audit rows 0.
counts (gens + 1, 3): ALLD, ALLC, n per state. fshist (gens x 10): n(g), T, S, V, sum B, births, pre-cleanup next
ALLD, ALLC, n, empty slots after the transition (K - stored n(g + 1)). run_fs returns (counts, audit, stats, stats_g1,
esum, bhist, fhist, fdhist, svhist, fshist, extinct_at) with extinct_at = -1 if never extinct. Rung 8's docstring
follows.

Rung 8 (rung8_starvation/PREREGISTRATION.md): rung 7's model with STARVATION.

Copy of rung7_food/model.py. With starve on, after the energy update individual i is starved if Erep_i < theta;
starved individuals cannot survive. Survivor counts are drawn by draw_survivors over the non-starved counts (if more
than n - n_rep are non-starved; otherwise all non-starved survive, no draw); births this generation = n - survivors.
remap picks survivor identities among each block's non-starved indices (with starve off the mask is all false and the
path is rung 7's). Reproduction is rung 7's (unfunded births may come from starved parents). svhist (gens x 4):
starved ALLC, DISC, ALLD, and unfunded births with a starved parent. run returns (counts, audit, stats, stats_g1,
esum, bhist, fhist, fdhist, svhist). Rung 7's docstring follows.

Rung 7 (rung7_food/PREREGISTRATION.md): rung 6d2's model with FOOD FROM THE ENVIRONMENT.

Copy of rung6d2_birth_cost/model.py. With food = F > 0, after play each generation F units are drawn one at a time,
unit to individual np.random.randint(0, n) (draw_food); reproduction energy Erep = net / k + food_i + lam * Ecar.
check_food: non-negative counts summing to F; check_energy_food: the energy update with food. With food = 0 no draws
are made and rung 6d2's expression and check are used unchanged. fdhist (gens x 3): food units received per strategy
(ALLC, DISC, ALLD). run returns (counts, audit, stats, stats_g1, esum, bhist, fhist, fdhist). Rung 6d2's docstring
follows.

Rung 6d2 (rung6d2_birth_cost/PREREGISTRATION.md): rung 6d1's model with BIRTHS THAT NEED ENERGY.

Copy of rung6d1_parents/model.py. With kappa > 0 the parent draw is draw_parents_budget: budgets
B_i = max(0, floor(Erep_i / kappa)); only individuals with remaining budget are eligible (weights 1 + s * Erep, zero
for the others); after each funded birth the parent's remaining budget drops and, at 0, its weight is set to 0 and
the cumulative sums are rebuilt; once no one is eligible, the remaining offspring are unfunded births drawn with the
original weights of all individuals. Post-cost energy Epost = Erep - kappa * funded is what survivors carry. With
kappa = 0 rung 6d1's draw is called unchanged and Epost = Erep. fhist (gens x 3 x 3): rows funded, unfunded, barred
(budget 0); columns ALLC, DISC, ALLD. run returns (counts, audit, stats, stats_g1, esum, bhist, fhist). Rung 6d1's
docstring follows.

Rung 6d1 (rung6d1_parents/PREREGISTRATION.md): rung 6c's model with parents drawn INDIVIDUALLY.

Copy of rung6c_energy/model.py. The only change: the n_rep offspring are drawn parent by parent with replacement
(draw_parents: frozen weights, cumulative sums over the current indices in block order, one uniform per offspring,
first index with cumulative weight strictly greater than u * total, the last index if rounding leaves none), after the
survivor counts and before mutation. Offspring counts per strategy are the births of that strategy's individuals. A
per-generation births histogram per strategy (0, 1, 2, 3, 4+ births, and the maximum) is returned as `bhist`
(gens x 3 x 6, strategies ALLC, DISC, ALLD); run returns (counts, audit, stats, stats_g1, esum, bhist). Rung 6c's
docstring follows.

Rung 6c (rung6c_energy/PREREGISTRATION.md): rung 6b's model with an ENERGY STORE.

Copy of rung6b_memory/model.py. Each individual carries energy: at reproduction Erep_i = net_i / k + lam * Ecar_i
(Ecar: energy carried from the previous reproduction, 0 for newborns and in generation 1); with lam > 0 reproduction
weights are 1 + s * Erep (with lam = 0 the original expression 1 + s * net / k is kept, so the arithmetic is rung
6b's). remap moves energy with the same survivor mapping as the views (newborns 0). Checks: energy update, transfer,
finiteness and the bound Erep >= -c / (1 - lam). Signed energy sums per strategy go to a separate array esum
(ALLC, DISC, ALLD). run returns (counts, audit, stats, stats_g1, esum). Rung 6b's docstring follows.

Rung 6b (rung6b_memory/PREREGISTRATION.md): rung 6a's model with SURVIVOR MEMORY.

Copy of rung6a_overlap/model.py. With memory on, after each generation's reproduction the surviving individuals are
chosen within each old strategy block (select_survivors: partial Fisher-Yates, blocks ALLD, ALLC, DISC, draws only if
0 < S < B), and remap() builds the next generation's view matrix: views between two survivors are carried, all others
start good (new layout: per block, survivors first, then offspring). remap checks the mapping and the carried views
and counts carried pairs and carried good views per target strategy (counters 29-35). With memory off nothing of this
runs and play resets the views as before, so the path equals rung 6a's. play's running good-view totals (gtype) are
initialised from the actual views. Rung 6a's docstring follows.

Rung 6a (rung6a_overlap/PREREGISTRATION.md): rung 5c's model with OVERLAPPING generations.

Copy of rung5c_partial_empathy/model.py. The only change is `generation`: after play, n_rep = round(r * n) slots are
replaced. Survivors (n - n_rep, uniform, strategy-blind) are drawn first as sequential hypergeometrics (ALLD, then ALLC
among the rest; no draw when a category is empty or full); offspring (n_rep) are drawn from all n parents by rung 5a's
fitness-weighted sequential binomials, then mutated (rung 4b's mutate_detail, offspring only). With r = 1 the survivor
step makes no draws, so the path is identical to rung 5c's. The audit row keeps its ten columns (offspring counts
before mutation, mutants, transfers, encounters) and appends survivor counts ALLC, DISC, ALLD (columns 10-12). Rung 5c's
docstring follows.

Rung 5c (rung5c_partial_empathy/PREREGISTRATION.md): rung 5b′'s model with PARTIAL empathy.

Copy of rung5b_empathy/model.py. The only change: each observation is empathetic independently with probability pe
(mask drawn in draw_masks after the flip loop, observers in ascending order, same stream; non-observers false). An
empathetic observer judges by the donor's pre-act view of the recipient (rec[d]), the others by their own (rec[w]).
pe is threaded through every function as an argument. Counter 28 counts empathetic observations. Rung 5b′'s docstring
follows.

Rung 5b (rung5b_empathy/PREREGISTRATION.md): rung 5a's model with EMPATHETIC judging, otherwise unchanged.

Copy of rung5a/model.py. The only rule change: an observer judges an unhelped act by simple standing using the
DONOR's pre-act view of the recipient, VT[r, d], instead of its own VT[r, w] (Radzvilavicius, Stewart and Plotkin
2019). apply_act reads VT[r, d]; check_act reads rec_before[d]; the sanity rule uses the donor's view. Diagnostics
(intent_refusal_obs_recgood, shuffled_refusal_obs_recgood) still use the observer's own pre-act view, so they measure
residual disagreement. Rung 5a's docstring follows.

Rung 5a of the indirect-reciprocity ladder (README.md, "Rung 5a"): rung 4b with private views.

There is no public record. VT[t, w] is observer w's view of target t (1 = good); the whole matrix is reset to good at
the start of every generation. In each encounter (donor d, recipient r):
  * a DISC consults with probability q its own view VT[r, d] (shuffled arm: VT[z, d] of a uniformly random z other
    than d and r) and intends to help if that view is good; a DISC that does not consult intends to help; ALLC always
    intends to help, ALLD never; an intended help fails with probability e;
  * every individual other than d and r observes independently with probability o and sets its view of the donor:
    standing: good if the donor helped, otherwise good iff its own view of the recipient (read before this act) is
    bad; image scoring: good iff the donor helped; the assigned view is flipped with probability a per observer
    (drawn exactly as independent Bernoulli trials via geometric gaps).
The model checks every act against the stored views (`check_act`): observers' views of the donor equal the rule,
everyone else's views of the donor and all views of the recipient are unchanged. Reproduction and mutation are
rung 4b's (shared code). Encounters, order of play and payoffs follow rung 4a.
"""

import numpy as np
from numba import njit

from ecological_models.nowak_mechanisms.indirect_reciprocity.ladder.rung4b.model import mutate_detail

N, B, C, S, K = 1000, 3.0, 1.0, 0.1, 10
TEST, SHUFFLED, IMAGE = 0, 1, 2
NOCHOICE = 3
NTM = 20  # thist: hunts, members, workers, successes, turned away, consulted-bad, unable, kin n, sums (see play_team), energy created, accepted while seen bad, team kin n, team sums
NST = 36
NGH = 8   # ghist: mutants, eligible births, consultations, refusals, unable (former ALLD), intended helps, helps,
          # execution failures (including unable)
NMV = 9   # mvhist: due, unpaid, paid by g >= 0.5, paid by g < 0.5, charged acts, payers, paid later, lost, written off
NGS = 6   # genestate: mean g, mean b, discriminators, unconditional, defectors, other
STATS = ("check_mismatch", "sanity_violations", "encounters", "helps", "consult_disc", "consult_good",
         "allc_intends", "observations", "flips", "intent_refusal_obs", "intent_refusal_obs_recgood",
         "shuffled_refusal_obs", "shuffled_refusal_obs_recgood", "exec_fail", "disc_turns",
         "consult_alld", "consult_alld_good", "consult_disc_rec", "consult_disc_rec_good", "consult_allc",
         "consult_allc_good", "intent_refusals", "goodview_allc", "views_allc", "goodview_disc", "views_disc",
         "goodview_alld", "views_alld", "empathetic_obs", "carried_pairs", "carried_good_allc", "carried_good_disc",
         "carried_good_alld", "carried_pairs_allc", "carried_pairs_disc", "carried_pairs_alld")
AUDIT = ("pre_allc", "pre_disc", "pre_alld", "m_allc", "m_disc", "m_alld", "allc_to_disc", "disc_to_allc",
         "alld_to_allc", "encounters")


@njit(cache=True)
def _seed(seed):
    np.random.seed(seed)


@njit(cache=True)
def _other(n, excl1, excl2):
    lo, hi = min(excl1, excl2), max(excl1, excl2)
    x = np.random.randint(0, n - 2)
    if x >= lo:
        x += 1
    if x >= hi:
        x += 1
    return x


@njit(cache=True)
def _geom(a):
    """Number of Bernoulli(a) failures before the next success."""
    u = np.random.random()
    while u == 0.0:
        u = np.random.random()
    return int(np.floor(np.log(u) / np.log(1.0 - a)))


@njit(cache=True)
def apply_act(VT, d, r, helped, observed, flip, image, emp):
    """Assessment of one act given the observation and flip masks (scripted-testable). Returns observations."""
    n = VT.shape[0]
    rec = VT[r]
    don = VT[d]
    cnt = 0
    for w in range(n):
        if observed[w]:
            cnt += 1
            if image:
                g = helped
            else:
                g = helped or ((rec[d] if emp[w] else rec[w]) == 0)   # empathetic: donor's view; else own
            if flip[w]:
                g = not g
            don[w] = 1 if g else 0
    return cnt


@njit(cache=True)
def check_act(VT, d, r, helped, observed, flip, image, don_before, rec_before, emp):
    """Number of stored views that differ from the rule (0 if the act was applied correctly)."""
    n = VT.shape[0]
    bad = 0
    for w in range(n):
        if VT[r, w] != rec_before[w]:
            bad += 1
        if observed[w]:
            if w == d or w == r:
                bad += 1
            g = helped if image else (helped or ((rec_before[d] if emp[w] else rec_before[w]) == 0))
            if flip[w]:
                g = not g
            if VT[d, w] != (1 if g else 0):
                bad += 1
        elif VT[d, w] != don_before[w] or emp[w]:       # non-observers are never empathetic
            bad += 1
    return bad


@njit(cache=True)
def encounter(VT, i, j, is_disc, is_allc, consult_u, fail_u, z, observed, flip, q, e, arm, stats, don_before,
              rec_before, emp):
    """One encounter given its random draws (consult_u, fail_u uniform; z the shuffled target; observation and flip
    masks): decision, assessment, stored-view check and diagnostics. Returns (helped, delta of good views of i)."""
    n = VT.shape[0]
    image = arm == IMAGE
    stats[2] += 1.0
    intends = False
    consulted = False
    view_bad = False
    if is_disc[i]:
        stats[14] += 1.0
        if consult_u < q:
            consulted = True
            stats[4] += 1.0
            v = VT[z, i] if arm == SHUFFLED else VT[j, i]
            intends = v == 1
            view_bad = not intends
            if intends:
                stats[5] += 1.0
            if not is_disc[j] and not is_allc[j]:
                stats[15] += 1.0
                if VT[j, i] == 1:
                    stats[16] += 1.0
            elif is_disc[j]:
                stats[17] += 1.0
                if VT[j, i] == 1:
                    stats[18] += 1.0
            else:
                stats[19] += 1.0
                if VT[j, i] == 1:
                    stats[20] += 1.0
        else:
            intends = True
    elif is_allc[i]:
        intends = True
        stats[6] += 1.0
    failed = intends and fail_u < e
    helped = intends and not failed
    if failed:
        stats[13] += 1.0
    if consulted and view_bad:
        stats[21] += 1.0
    if helped:
        stats[3] += 1.0
    g_before = 0
    for w in range(n):
        don_before[w] = VT[i, w]
        rec_before[w] = VT[j, w]
        g_before += VT[i, w]
    cnt = apply_act(VT, i, j, helped, observed, flip, image, emp)
    stats[7] += cnt
    mism = check_act(VT, i, j, helped, observed, flip, image, don_before, rec_before, emp)
    stats[0] += mism
    if mism > 0:
        raise ValueError("stored-view check failed")
    coop = is_disc[i] or is_allc[i]
    g_after = 0
    for w in range(n):
        g_after += VT[i, w]
        if not observed[w]:
            continue
        if flip[w]:
            stats[8] += 1.0
        if emp[w]:
            stats[28] += 1.0
        rec_good = rec_before[w] == 1
        if consulted and view_bad:
            if arm == SHUFFLED:
                stats[11] += 1.0
                if rec_good:
                    stats[12] += 1.0
            else:
                stats[9] += 1.0
                if rec_good:
                    stats[10] += 1.0
        if arm == TEST and coop:
            violation = is_allc[i] and not intends
            view_good = (rec_before[i] == 1) if emp[w] else (rec_before[w] == 1)
            refused = consulted and view_bad
            cause = (failed or refused) and view_good
            if (VT[i, w] == 0) != (cause != flip[w]):
                violation = True
            if violation:
                stats[1] += 1.0
                raise ValueError("private-standing sanity rule violated")
    return helped, g_after - g_before


@njit(cache=True)
def draw_masks(n, i, j, o, a, until_flip, observed, flip, pe, emp):
    """Observation mask (each w other than i and j with probability o; exact fair bits for o = 0.5) and flip mask
    (independent Bernoulli(a) per observation via geometric gaps carried across acts). Returns the new gap."""
    for w in range(n):
        observed[w] = False
        flip[w] = False
        emp[w] = False
    if o >= 1.0:
        for w in range(n):
            observed[w] = True
    elif o == 0.5:
        w = 0
        while w < n:
            bits = np.random.randint(0, 1 << 62)
            for t in range(62):
                if w >= n:
                    break
                observed[w] = (bits >> t) & 1 == 1
                w += 1
    else:
        for w in range(n):
            observed[w] = np.random.random() < o
    observed[i] = False
    observed[j] = False
    if a > 0.0:
        for w in range(n):
            if observed[w]:
                if until_flip == 0:
                    flip[w] = True
                    until_flip = _geom(a)
                else:
                    until_flip -= 1
    for w in range(n):                    # empathy mask: after the flip loop, observers in ascending order
        if observed[w]:
            emp[w] = np.random.random() < pe
    return until_flip


@njit(cache=True)
def play(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset):
    """One generation's encounters with private views; net payoff per individual (not yet divided by k).
    With gen1, stats[22..27] accumulate after every encounter the good views held about each strategy and the
    number of views (an encounter-time average over generation 1)."""
    n = is_disc.shape[0]
    net = np.zeros(n)
    if reset:
        VT[:, :] = 1
        for t in range(n):
            VT[t, t] = 0                  # no self-views (never consulted)
    order = np.arange(n)
    observed = np.zeros(n, dtype=np.bool_)
    flip = np.zeros(n, dtype=np.bool_)
    emp = np.zeros(n, dtype=np.bool_)
    don_before = np.empty(n, np.uint8)
    rec_before = np.empty(n, np.uint8)
    n_allc = 0
    n_disc = 0
    for t in range(n):
        if is_disc[t]:
            n_disc += 1
        elif is_allc[t]:
            n_allc += 1
    n_alld = n - n_allc - n_disc
    gtype = np.zeros(3)                   # good views held about each strategy, from the actual views
    for t in range(n):
        ti = 1 if is_disc[t] else (0 if is_allc[t] else 2)
        rs = 0
        for w in range(n):
            if w != t:
                rs += VT[t, w]
        gtype[ti] += rs
    until_flip = _geom(a) if a > 0.0 else -1
    for _ in range(k):
        for x in range(n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = order[x]
            order[x] = order[y]
            order[y] = tmp
        for idx in range(n):
            i = order[idx]
            j = np.random.randint(0, n - 1)
            if j >= i:
                j += 1
            consult_u = np.random.random() if is_disc[i] else 1.0
            z = _other(n, i, j) if (arm == SHUFFLED and is_disc[i] and consult_u < q) else -1
            fail_u = np.random.random() if e > 0.0 else 1.0
            until_flip = draw_masks(n, i, j, o, a, until_flip, observed, flip, pe, emp)
            helped, dg = encounter(VT, i, j, is_disc, is_allc, consult_u, fail_u, z, observed, flip, q, e, arm,
                                   stats, don_before, rec_before, emp)
            if helped:
                net[i] -= c
                net[j] += b
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            gtype[ti] += dg
            if gen1:
                stats[22] += gtype[0]
                stats[23] += (n - 1) * n_allc
                stats[24] += gtype[1]
                stats[25] += (n - 1) * n_disc
                stats[26] += gtype[2]
                stats[27] += (n - 1) * n_alld
    return net


@njit(cache=True)
def draw_survivors(n_alld, n_allc, n, n_surv):
    """Survivor counts (ALLD, ALLC, DISC) of n_surv drawn uniformly without replacement: sequential hypergeometrics,
    ALLD first, then ALLC among the rest; no draw when n_surv is 0 or a category is empty or the whole remainder."""
    sa, sc = 0, 0
    if n_surv > 0:
        if n_alld == n:
            sa = n_surv
        elif n_alld > 0:
            sa = np.random.hypergeometric(n_alld, n - n_alld, n_surv)
        rest, left = n - n_alld, n_surv - sa
        if left > 0 and n_allc > 0:
            if n_allc == rest:
                sc = left
            else:
                sc = np.random.hypergeometric(n_allc, rest - n_allc, left)
    return sa, sc, n_surv - sa - sc


@njit(cache=True)
def check_energy(net, k, lam, Ecar_before, Erep, c):
    """Mismatches of an energy update: each Erep equals net / k + lam * carried energy (tolerance 1e-12), is finite and
    is at least -c / (1 - lam) - 1e-9."""
    bad = 0
    bound = -c / (1.0 - lam) - 1e-9
    for i in range(Erep.shape[0]):
        if not np.isfinite(Erep[i]) or abs(Erep[i] - (net[i] / k + lam * Ecar_before[i])) > 1e-12 or Erep[i] < bound:
            bad += 1
    return bad


@njit(cache=True)
def draw_food(n, F, food):
    """F units, one at a time, each to individual randint(0, n); food[i] = units received."""
    for i in range(n):
        food[i] = 0
    for u in range(F):
        food[np.random.randint(0, n)] += 1


@njit(cache=True)
def check_food(food, F):
    """Mismatches: negative counts, or a total other than F."""
    bad = 0
    tot = 0
    for i in range(food.shape[0]):
        if food[i] < 0:
            bad += 1
        tot += food[i]
    if tot != F:
        bad += 1
    return bad


@njit(cache=True)
def check_energy_food(net, k, lam, Ecar_before, food, Erep, c):
    """As check_energy, with Erep = net / k + food + lam * carried energy (tolerance 1e-12)."""
    bad = 0
    bound = -c / (1.0 - lam) - 1e-9
    for i in range(Erep.shape[0]):
        if not np.isfinite(Erep[i]) or abs(Erep[i] - (net[i] / k + food[i] + lam * Ecar_before[i])) > 1e-12 \
                or Erep[i] < bound:
            bad += 1
    return bad


@njit(cache=True)
def check_energy_transfer(Erep_old, Ecar_new, surv_old, surv_new):
    """Mismatches of the energy remap: each survivor's carried energy equals its old reproduction energy exactly; every
    other position (a newborn) carries 0."""
    n = Ecar_new.shape[0]
    bad = 0
    is_surv = np.zeros(n, np.bool_)
    for u in range(surv_old.shape[0]):
        is_surv[surv_new[u]] = True
        if Ecar_new[surv_new[u]] != Erep_old[surv_old[u]]:
            bad += 1
    for t in range(n):
        if not is_surv[t] and Ecar_new[t] != 0.0:
            bad += 1
    return bad


@njit(cache=True)
def draw_parents(f, n_rep, births):
    """births[i] = number of the n_rep offspring whose parent is i: inverse-cdf, one uniform per offspring."""
    n = f.shape[0]
    cum = np.empty(n)
    acc = 0.0
    for i in range(n):
        acc += f[i]
        cum[i] = acc
    tot = cum[n - 1]
    for i in range(n):
        births[i] = 0
    for _ in range(n_rep):
        x = np.random.random() * tot
        idx = np.searchsorted(cum, x, side="right")    # first index with cum > x
        if idx >= n:
            idx = n - 1
        births[idx] += 1


@njit(cache=True)
def _cum(w, cum):
    acc = 0.0
    for i in range(w.shape[0]):
        acc += w[i]
        cum[i] = acc
    return acc


@njit(cache=True)
def draw_parents_budget(f, n_rep, budget, births, funded):
    """Budgeted parent draw (see the module docstring). Returns the number of unfunded births."""
    n = f.shape[0]
    w = np.empty(n)
    rem = budget.copy()
    for i in range(n):
        births[i] = 0
        funded[i] = 0
        w[i] = f[i] if rem[i] > 0 else 0.0
    cum = np.empty(n)
    tot = _cum(w, cum)
    cum_all = np.empty(n)
    tot_all = _cum(f, cum_all)
    unfunded = 0
    for _ in range(n_rep):
        u = np.random.random()
        if tot > 0.0:
            idx = np.searchsorted(cum, u * tot, side="right")
            if idx >= n or w[idx] == 0.0:            # rounding fallback: the last eligible index
                idx = n - 1
                while w[idx] == 0.0:
                    idx -= 1
            births[idx] += 1
            funded[idx] += 1
            rem[idx] -= 1
            if rem[idx] == 0:
                w[idx] = 0.0
                tot = _cum(w, cum)
        else:                                        # shortfall: original weights of all, no cost
            idx = np.searchsorted(cum_all, u * tot_all, side="right")
            if idx >= n:
                idx = n - 1
            births[idx] += 1
            unfunded += 1
    return unfunded


@njit(cache=True)
def check_budget(budget, funded, n_rep, unfunded, Erep, Epost, kappa):
    """Mismatches: funded <= budget; sum funded = min(n_rep, sum budget); unfunded = max(0, n_rep - sum budget);
    Epost = Erep - kappa * funded (tolerance 1e-12)."""
    bad = 0
    sb, sf = 0, 0
    for i in range(budget.shape[0]):
        if funded[i] < 0 or funded[i] > budget[i] or budget[i] < 0:
            bad += 1
        sb += budget[i]
        sf += funded[i]
        if abs(Epost[i] - (Erep[i] - kappa * funded[i])) > 1e-12:
            bad += 1
    if sf != min(n_rep, sb) or unfunded != max(0, n_rep - sb):
        bad += 1
    return bad


@njit(cache=True)
def check_starve(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd, n_surv):
    """Mismatches: starved <=> Erep < theta; non-starved counts per block; survivors per block <= non-starved and
    summing to min(n_surv, U)."""
    bad = 0
    ca, cc, cd = 0, 0, 0
    for i in range(Erep.shape[0]):
        if starved[i] != (Erep[i] < theta):
            bad += 1
        if not starved[i]:
            if i < n_alld:
                ca += 1
            elif i < n_alld + n_allc:
                cc += 1
            else:
                cd += 1
    if (ca, cc, cd) != (ua, uc, ud):
        bad += 1
    if sa < 0 or sc < 0 or sd < 0 or sa > ua or sc > uc or sd > ud or sa + sc + sd != min(n_surv, ua + uc + ud):
        bad += 1
    return bad


@njit(cache=True)
def check_births(births, n_alld, n_allc, n_rep, na, nc, nd):
    """Mismatches: births non-negative, summing to n_rep, and per-strategy sums equal to the offspring counts."""
    bad = 0
    tot, sa_, sc_, sd_ = 0, 0, 0, 0
    for i in range(births.shape[0]):
        if births[i] < 0:
            bad += 1
        tot += births[i]
        if i < n_alld:
            sa_ += births[i]
        elif i < n_alld + n_allc:
            sc_ += births[i]
        else:
            sd_ += births[i]
    if tot != n_rep or sa_ != na or sc_ != nc or sd_ != nd:
        bad += 1
    return bad


@njit(cache=True)
def generation(n_alld, n_allc, n, k, b, c, q, o, e, a, s, mu, arm, stats, audit_row, VT, gen1, pe, n_rep, reset,
               lam, Ecar, Erep, esum, births, bh_row, kappa, cost):
    """Returns (n_alld, n_allc) of the next generation; reproduction and mutation exactly as rung 4b."""
    Epost, budget, funded, fh_row, food, F, fd_row, starved, theta, starve, sv_row = cost   # packed: Python passes > 30 arguments as **kwargs
    is_disc = np.ones(n, dtype=np.bool_)
    is_disc[:n_alld + n_allc] = False
    is_allc = np.zeros(n, dtype=np.bool_)
    is_allc[n_alld:n_alld + n_allc] = True
    enc0 = stats[2]
    net = play(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset)
    audit_row[9] = stats[2] - enc0
    if F == 0:                                     # rung 6d2's energy update, unchanged (no draws)
        for i in range(n):
            Erep[i] = net[i] / k + lam * Ecar[i]
        if check_energy(net, k, lam, Ecar, Erep, c) > 0:
            raise ValueError("energy check failed")
    else:
        draw_food(n, F, food)
        if check_food(food, F) > 0:
            raise ValueError("food check failed")
        for i in range(n):
            Erep[i] = net[i] / k + food[i] + lam * Ecar[i]
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            fd_row[ti] += food[i]
        if check_energy_food(net, k, lam, Ecar, food, Erep, c) > 0:
            raise ValueError("energy check failed")
    for i in range(n):
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        esum[ti] += Erep[i]
    if lam == 0.0 and F == 0:
        f = 1.0 + s * net / k                     # rung 6b's expression, bit-identical (only without food)
    else:
        f = 1.0 + s * Erep
    for i in range(n):
        if not np.isfinite(f[i]) or f[i] <= 0.0:
            raise ValueError("energy check failed")
    if not starve:
        sa, sc, sd = draw_survivors(n_alld, n_allc, n, n - n_rep)     # survivors first: uniform, strategy-blind
    else:
        ua, uc, ud = 0, 0, 0
        for i in range(n):
            starved[i] = Erep[i] < theta
            if not starved[i]:
                if i < n_alld:
                    ua += 1
                elif i < n_alld + n_allc:
                    uc += 1
                else:
                    ud += 1
            else:
                ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
                sv_row[ti] += 1
        U = ua + uc + ud
        if U > n - n_rep:                        # uniform among the non-starved
            sa, sc, sd = draw_survivors(ua, uc, U, n - n_rep)
        else:                                    # every non-starved individual survives, no draw
            sa, sc, sd = ua, uc, ud
        if check_starve(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd, n - n_rep) > 0:
            raise ValueError("starvation check failed")
        n_rep = n - (sa + sc + sd)               # births this generation
    if kappa == 0.0:                               # rung 6d1's draw, unchanged
        draw_parents(f, n_rep, births)
        for i in range(n):
            Epost[i] = Erep[i]
            funded[i] = births[i]
            budget[i] = 0
        unfunded = 0
    else:
        for i in range(n):
            budget[i] = max(0, int(np.floor(Erep[i] / kappa)))
        unfunded = draw_parents_budget(f, n_rep, budget, births, funded)
        for i in range(n):
            Epost[i] = Erep[i] - kappa * funded[i]
        if check_budget(budget, funded, n_rep, unfunded, Erep, Epost, kappa) > 0:
            raise ValueError("birth budget check failed")
        if starve:
            for i in range(n):
                if starved[i]:
                    if theta <= kappa and budget[i] != 0:
                        raise ValueError("starvation check failed")
                    sv_row[3] += births[i] - funded[i]
    for i in range(n):                             # funded / unfunded / barred per strategy (ALLC, DISC, ALLD)
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        fh_row[0, ti] += funded[i]
        fh_row[1, ti] += births[i] - funded[i]
        if kappa > 0.0 and budget[i] == 0:
            fh_row[2, ti] += 1
    na, nc = 0, 0
    for i in range(n):
        if i < n_alld:
            na += births[i]
        elif i < n_alld + n_allc:
            nc += births[i]
    nd = n_rep - na - nc
    if check_births(births, n_alld, n_allc, n_rep, na, nc, nd) > 0:
        raise ValueError("births check failed")
    for i in range(n):                             # histogram per strategy: ALLC 0, DISC 1, ALLD 2; bins 0..4+, max
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        bi = births[i] if births[i] < 4 else 4
        bh_row[ti, bi] += 1
        if births[i] > bh_row[ti, 5]:
            bh_row[ti, 5] = births[i]
    audit_row[0] = nc
    audit_row[1] = nd
    audit_row[2] = na
    nc, nd, na, m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mutate_detail(nc, nd, na, mu)
    audit_row[3] = m_c
    audit_row[4] = m_d
    audit_row[5] = m_a
    audit_row[6] = c_to_d
    audit_row[7] = d_to_c
    audit_row[8] = a_to_c
    audit_row[10] = sc
    audit_row[11] = sd
    audit_row[12] = sa
    return na + sa, nc + sc


@njit(cache=True)
def select_survivors(idx, s_cnt):
    """Partial Fisher-Yates on a block's ascending indices: if 0 < S < B, for i < S swap idx[i] with
    idx[i + randint(0, B - i)]; survivors are idx[:S]. No draw if S = 0 or S = B."""
    b_sz = idx.shape[0]
    if 0 < s_cnt < b_sz:
        for i in range(s_cnt):
            j = i + np.random.randint(0, b_sz - i)
            tmp = idx[i]
            idx[i] = idx[j]
            idx[j] = tmp
    return idx[:s_cnt].copy()


@njit(cache=True)
def check_remap(VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts):
    """Mismatches of a remap: survivor indices unique, in range and in their old block; per-type survivor counts equal
    to cnts and not above block sizes; new positions in range, unique and exactly the first cnts[blk] slots of the new
    block (survivors first); carried cells equal to the old pair; all other off-diagonal cells good; diagonal zero;
    S(S - 1) carried cells. new_lo = [0, new_na, new_na + new_nc, n]."""
    n = VT.shape[0]
    S = surv_old.shape[0]
    bad = 0
    for u in range(S):                            # ranges first: never index with an invalid value
        if surv_old[u] < 0 or surv_old[u] >= n or surv_new[u] < 0 or surv_new[u] >= n or \
                surv_type[u] < 0 or surv_type[u] > 2:
            bad += 1
    if bad > 0:
        return bad
    per = np.zeros(3, np.int64)
    for u in range(S):
        blk = surv_type[u]
        if blk < 0 or blk > 2:
            bad += 1
            continue
        per[blk] += 1
        p = surv_new[u]
        if p < 0 or p >= n or p < new_lo[blk] or p >= new_lo[blk] + cnts[blk] or new_lo[blk] + cnts[blk] > new_lo[blk + 1]:
            bad += 1
    for blk in range(3):
        if per[blk] != cnts[blk]:
            bad += 1
    for t in range(n):
        if VT_new[t, t] != 0:
            bad += 1
    seen = np.zeros(n, np.bool_)
    for u in range(S):
        t = surv_old[u]
        blk = surv_type[u]
        if t < old_lo[blk] or t >= old_lo[blk + 1] or seen[t]:
            bad += 1
        else:
            seen[t] = True
    for blk in range(3):
        if cnts[blk] > old_lo[blk + 1] - old_lo[blk]:
            bad += 1
    seen_new = np.zeros(n, np.bool_)
    for u in range(S):
        if seen_new[surv_new[u]]:
            bad += 1
        seen_new[surv_new[u]] = True
    carried = np.zeros((n, n), np.bool_)
    for u in range(S):
        for v in range(S):
            if u != v:
                carried[surv_new[u], surv_new[v]] = True
                if VT_new[surv_new[u], surv_new[v]] != VT[surv_old[u], surv_old[v]]:
                    bad += 1
    n_car = 0
    for t in range(n):
        for w in range(n):
            if t == w:
                continue
            if carried[t, w]:
                n_car += 1
            elif VT_new[t, w] != 1:
                bad += 1
    if n_car != S * (S - 1):
        bad += 1
    return bad


@njit(cache=True)
def remap(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, Erep, Ecar, starved):
    """Choose surviving individuals per old block, build the new view matrix (carried survivor-survivor views, all
    others good, diagonal 0), check it (check_remap), count carried pairs, copy it into VT. Returns mismatches."""
    n = VT.shape[0]
    old_lo = np.array([0, old_na, old_na + old_nc, n])
    new_lo = np.array([0, new_na, new_na + new_nc, n])
    cnts = np.array([sa, sc, sd])                 # block order ALLD, ALLC, DISC
    S = sa + sc + sd
    surv_old = np.empty(S, np.int64)
    surv_new = np.empty(S, np.int64)
    surv_type = np.empty(S, np.int64)             # 0 ALLD, 1 ALLC, 2 DISC
    pos = 0
    for blk in range(3):
        m = 0                                     # the block's non-starved indices, ascending
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                m += 1
        idx = np.empty(m, np.int64)
        m = 0
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                idx[m] = t
                m += 1
        if cnts[blk] > m:
            return 1
        chosen = select_survivors(idx, cnts[blk])
        for u in range(chosen.shape[0]):
            surv_old[pos] = chosen[u]
            surv_new[pos] = new_lo[blk] + u
            surv_type[pos] = blk
            pos += 1
    VT_new[:, :] = 1
    for t in range(n):
        VT_new[t, t] = 0
    for u in range(S):
        for v in range(S):
            if u != v:
                VT_new[surv_new[u], surv_new[v]] = VT[surv_old[u], surv_old[v]]
    bad = check_remap(VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts)
    for u in range(S):                            # no starved survivor
        if starved[surv_old[u]]:
            bad += 1
    stats[29] += S * (S - 1)
    for u in range(S):                            # per target strategy: carried good views and carried pairs
        g_sum = 0
        for v in range(S):
            if u != v:
                g_sum += VT_new[surv_new[u], surv_new[v]]
        if surv_type[u] == 1:
            stats[30] += g_sum
            stats[33] += S - 1
        elif surv_type[u] == 2:
            stats[31] += g_sum
            stats[34] += S - 1
        else:
            stats[32] += g_sum
            stats[35] += S - 1
    VT[:, :] = VT_new
    for t in range(n):                            # energy: survivors keep their reproduction energy, newborns 0
        Ecar[t] = 0.0
    for u in range(S):
        Ecar[surv_new[u]] = Erep[surv_old[u]]
    bad += check_energy_transfer(Erep, Ecar, surv_old, surv_new)
    if bad > 0:
        stats[0] += bad
    return bad


@njit(cache=True)
def chunk(na, nc, g0, g1, counts, audit, n, k, b, c, q, o, e, a, s, mu, arm, stats, stats_g1, VT, pe, n_rep,
          memory, VT_new, lam, Ecar, Erep, esum, births, bhist, kappa, cost):
    """Generations g0..g1-1 (0-based); writes counts[g + 1] and audit[g]. With memory, the views for generation g + 1
    are built by remap after generation g (counters into stats, the run total beyond generation 1)."""
    Epost, budget, funded, fhist, food, F, fdhist, starved, theta, starve, svhist = cost
    for g in range(g0, g1):
        st = stats_g1 if g == 0 else stats
        old_na, old_nc = na, nc
        na, nc = generation(na, nc, n, k, b, c, q, o, e, a, s, mu, arm, st, audit[g], VT, g == 0, pe, n_rep,
                            (g == 0) or (not memory), lam, Ecar, Erep, esum, births, bhist[g],
                            kappa, (Epost, budget, funded, fhist[g], food, F, fdhist[g], starved, theta, starve, svhist[g]))
        if memory:
            sc, sd, sa = audit[g, 10], audit[g, 11], audit[g, 12]
            if remap(VT, VT_new, old_na, old_nc, na, nc, sa, sc, sd, stats, Epost, Ecar, starved) > 0:
                raise ValueError("survivor-memory check failed")
        counts[g + 1, 0] = na
        counts[g + 1, 1] = nc
    return na, nc


def run(q, o, e, a, mu, start, arm, seed, gens=2000, n=N, k=K, b=B, c=C, s=S, heartbeat=None, every=100, pe=1.0, r=1.0, memory=False, lam=0.0, kappa=0.0, food=0, starve=False, theta=1.0, free_space=False, space=False, grid=None, ro=0, fcap=0, share=False, forage=False, pdeath=-1.0, catch=0, genes=False, sigma=0.05, rand_place=False, imit_p=0.0, markers=False, disc_defect=False):
    """start = (ALLC, DISC, ALLD). Returns (counts [ALLD, ALLC] per generation, audit, stats gens 2.., stats gen 1).
    heartbeat(g) is called every `every` generations (from Python; the random stream continues across chunks)."""
    if space:
        if not free_space or grid is None:
            raise ValueError("space needs free_space and grid = (W, H)")
        return run_sp(q, o, e, a, mu, start, arm, seed, grid, gens=gens, n=n, k=k, b=b, c=c, s=s,
                      heartbeat=heartbeat, every=every, pe=pe, r=r, memory=memory, lam=lam, kappa=kappa, food=food,
                      starve=starve, theta=theta, ro=ro, fcap=fcap, share=share, forage=forage, pdeath=pdeath, catch=catch, genes=genes, sigma=sigma, rand_place=rand_place, imit_p=imit_p, markers=markers, disc_defect=disc_defect)
    if ro != 0 or fcap != 0 or share or forage or pdeath >= 0 or catch != 0 or genes or rand_place or imit_p != 0 or markers or disc_defect:
        raise ValueError("ro needs space")
    if free_space:
        return run_fs(q, o, e, a, mu, start, arm, seed, gens=gens, n=n, k=k, b=b, c=c, s=s, heartbeat=heartbeat,
                      every=every, pe=pe, r=r, memory=memory, lam=lam, kappa=kappa, food=food, starve=starve,
                      theta=theta)
    if not (np.isfinite(lam) and 0.0 <= lam < 1.0) or s * c / (1.0 - lam) >= 1.0:
        raise ValueError("fitness could become non-positive")
    if not (np.isfinite(kappa) and kappa >= 0.0) or (kappa > 0.0 and not memory):
        raise ValueError("bad birth cost")
    if not np.isfinite(theta) or (starve and not memory):
        raise ValueError("starvation needs a finite theta and survivor identities (memory on)")
    if int(food) != food or food < 0:
        raise ValueError("food must be a non-negative integer number of units")
    if lam > 0.0 and not memory:
        raise ValueError("an energy store needs survivor identities (memory on)")
    if not (0.0 < r <= 1.0 and 0.0 <= pe <= 1.0 and 0.0 < o <= 1.0 and 0.0 <= e < 1.0 and 0.0 <= a < 0.5 and 0.0 <= mu < 1.0):
        raise ValueError("bad parameters")
    xc, xd, xa = start
    if abs(xc + xd + xa - 1.0) > 1e-9:
        raise ValueError("start shares must sum to 1")
    _seed(seed)
    stats, stats_g1 = np.zeros(NST), np.zeros(NST)
    counts = np.empty((gens + 1, 2), np.int64)
    audit = np.zeros((gens, 13), np.int64)
    n_rep = int(round(r * n))
    na, nc = int(round(xa * n)), int(round(xc * n))
    counts[0, 0], counts[0, 1] = na, nc
    VT = np.ones((n, n), np.uint8)
    VT_new = np.ones((n, n), np.uint8)
    Ecar = np.zeros(n)
    Erep = np.zeros(n)
    esum = np.zeros(3)
    births = np.zeros(n, np.int64)
    bhist = np.zeros((gens, 3, 6), np.int64)
    Epost = np.zeros(n)
    budget = np.zeros(n, np.int64)
    funded = np.zeros(n, np.int64)
    fhist = np.zeros((gens, 3, 3), np.int64)
    food_arr = np.zeros(n, np.int64)
    fdhist = np.zeros((gens, 3), np.int64)
    starved = np.zeros(n, np.bool_)
    svhist = np.zeros((gens, 4), np.int64)
    for g0 in range(0, gens, every):
        g1 = min(gens, g0 + every)
        na, nc = chunk(na, nc, g0, g1, counts, audit, n, k, b, c, q, o, e, a, s, float(mu), arm, stats, stats_g1, VT,
                       float(pe), n_rep, bool(memory), VT_new, float(lam), Ecar, Erep, esum, births, bhist, float(kappa), (Epost, budget, funded, fhist, food_arr, int(food), fdhist, starved, float(theta), bool(starve), svhist))
        if heartbeat is not None:
            heartbeat(g1)
    return counts, audit, stats, stats_g1, esum, bhist, fhist, fdhist, svhist


# ---------------------------------------------------------------- rung 9: births into free space

NFS = 10   # fshist columns: n, T, S, V, sumB, births, post ALLD, post ALLC, post n, empty slots


@njit(cache=True)
def budgets(Erep, kappa, budget):
    """B_i = max(0, floor(E_i / kappa)); returns the sum."""
    sb = 0
    for i in range(Erep.shape[0]):
        budget[i] = max(0, int(np.floor(Erep[i] / kappa)))
        sb += budget[i]
    return sb


@njit(cache=True)
def generation_fs(n_alld, n_allc, cap, k, b, c, q, o, e, a, s, mu, arm, stats, audit_row, VT, gen1, pe, reset,
                  lam, Ecar, Erep, esum, births, bh_row, kappa, cost):
    """One free-space transition on the n = VT.shape[0] living individuals. Returns (ALLD, ALLC, n) of the next state
    before any extinction cleanup. All per-individual arrays have length n."""
    Epost, budget, funded, fh_row, food, F, fd_row, starved, theta, sv_row, fs_row = cost
    n = VT.shape[0]
    is_disc = np.ones(n, dtype=np.bool_)
    is_disc[:n_alld + n_allc] = False
    is_allc = np.zeros(n, dtype=np.bool_)
    is_allc[n_alld:n_alld + n_allc] = True
    enc0 = stats[2]
    net = play(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset)
    audit_row[9] = stats[2] - enc0
    draw_food(n, F, food)
    if check_food(food, F) > 0:
        raise ValueError("food check failed")
    for i in range(n):
        Erep[i] = net[i] / k + food[i] + lam * Ecar[i]
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        fd_row[ti] += food[i]
    if check_energy_food(net, k, lam, Ecar, food, Erep, c) > 0:
        raise ValueError("energy check failed")
    for i in range(n):
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        esum[ti] += Erep[i]
    f = 1.0 + s * Erep
    for i in range(n):
        if not np.isfinite(f[i]) or f[i] <= 0.0:
            raise ValueError("energy check failed")
    ua, uc, ud = 0, 0, 0
    for i in range(n):
        starved[i] = Erep[i] < theta
        if not starved[i]:
            if i < n_alld:
                ua += 1
            elif i < n_alld + n_allc:
                uc += 1
            else:
                ud += 1
        else:
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            sv_row[ti] += 1
    U = ua + uc + ud
    T = n // 2
    if U > T:                                     # uniform among the non-starved
        sa, sc, sd = draw_survivors(ua, uc, U, T)
    else:                                         # every non-starved individual survives, no draw
        sa, sc, sd = ua, uc, ud
    if check_starve(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd, T) > 0:
        raise ValueError("starvation check failed")
    S = sa + sc + sd
    V = cap - S
    sb = budgets(Erep, kappa, budget)
    n_rep = min(V, sb)                            # births only into free space, only if paid for
    unfunded = draw_parents_budget(f, n_rep, budget, births, funded)
    for i in range(n):
        Epost[i] = Erep[i] - kappa * funded[i]
    if unfunded != 0 or check_budget(budget, funded, n_rep, unfunded, Erep, Epost, kappa) > 0:
        raise ValueError("birth budget check failed")
    for i in range(n):
        if births[i] != funded[i] or (funded[i] > 0 and Epost[i] < 0.0):
            raise ValueError("birth budget check failed")
        if starved[i]:
            if theta <= kappa and budget[i] != 0:
                raise ValueError("starvation check failed")
            sv_row[3] += births[i] - funded[i]
    for i in range(n):                             # funded / unfunded / barred per strategy (ALLC, DISC, ALLD)
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        fh_row[0, ti] += funded[i]
        fh_row[1, ti] += births[i] - funded[i]
        if budget[i] == 0:
            fh_row[2, ti] += 1
    na, nc = 0, 0
    for i in range(n):
        if i < n_alld:
            na += births[i]
        elif i < n_alld + n_allc:
            nc += births[i]
    nd = n_rep - na - nc
    if check_births(births, n_alld, n_allc, n_rep, na, nc, nd) > 0:
        raise ValueError("births check failed")
    for i in range(n):
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        bi = births[i] if births[i] < 4 else 4
        bh_row[ti, bi] += 1
        if births[i] > bh_row[ti, 5]:
            bh_row[ti, 5] = births[i]
    audit_row[0] = nc
    audit_row[1] = nd
    audit_row[2] = na
    nc, nd, na, m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mutate_detail(nc, nd, na, mu)
    audit_row[3] = m_c
    audit_row[4] = m_d
    audit_row[5] = m_a
    audit_row[6] = c_to_d
    audit_row[7] = d_to_c
    audit_row[8] = a_to_c
    audit_row[10] = sc
    audit_row[11] = sd
    audit_row[12] = sa
    n_next = S + n_rep
    if n_next < 0 or n_next > cap or na + sa + nc + sc > n_next:
        raise ValueError("free-space check failed")
    fs_row[0] = n
    fs_row[1] = T
    fs_row[2] = S
    fs_row[3] = V
    fs_row[4] = sb
    fs_row[5] = n_rep
    fs_row[6] = na + sa
    fs_row[7] = nc + sc
    fs_row[8] = n_next
    return na + sa, nc + sc, n_next


@njit(cache=True)
def check_remap_fs(VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts):
    """check_remap with different old and new sizes (n_old = VT.shape[0], n_new = VT_new.shape[0])."""
    n_old = VT.shape[0]
    n_new = VT_new.shape[0]
    S = surv_old.shape[0]
    bad = 0
    for u in range(S):
        if surv_old[u] < 0 or surv_old[u] >= n_old or surv_new[u] < 0 or surv_new[u] >= n_new or \
                surv_type[u] < 0 or surv_type[u] > 2:
            bad += 1
    if bad > 0:
        return bad
    per = np.zeros(3, np.int64)
    for u in range(S):
        blk = surv_type[u]
        per[blk] += 1
        p = surv_new[u]
        if p < new_lo[blk] or p >= new_lo[blk] + cnts[blk] or new_lo[blk] + cnts[blk] > new_lo[blk + 1]:
            bad += 1
    for blk in range(3):
        if per[blk] != cnts[blk]:
            bad += 1
    for t in range(n_new):
        if VT_new[t, t] != 0:
            bad += 1
    seen = np.zeros(n_old, np.bool_)
    for u in range(S):
        t = surv_old[u]
        blk = surv_type[u]
        if t < old_lo[blk] or t >= old_lo[blk + 1] or seen[t]:
            bad += 1
        else:
            seen[t] = True
    for blk in range(3):
        if cnts[blk] > old_lo[blk + 1] - old_lo[blk]:
            bad += 1
    seen_new = np.zeros(n_new, np.bool_)
    for u in range(S):
        if seen_new[surv_new[u]]:
            bad += 1
        seen_new[surv_new[u]] = True
    carried = np.zeros((n_new, n_new), np.bool_)
    for u in range(S):
        for v in range(S):
            if u != v:
                carried[surv_new[u], surv_new[v]] = True
                if VT_new[surv_new[u], surv_new[v]] != VT[surv_old[u], surv_old[v]]:
                    bad += 1
    n_car = 0
    for t in range(n_new):
        for w in range(n_new):
            if t == w:
                continue
            if carried[t, w]:
                n_car += 1
            elif VT_new[t, w] != 1:
                bad += 1
    if n_car != S * (S - 1):
        bad += 1
    return bad


@njit(cache=True)
def remap_fs(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, Epost, Ecar_new, starved):
    """rung 8's remap from n_old = VT.shape[0] into n_new = VT_new.shape[0] slots: same survivor identity draws
    (partial Fisher-Yates over each block's non-starved indices, blocks ALLD, ALLC, DISC); VT_new and Ecar_new are
    filled (survivors keep views of each other and their post-cost energy; newborns all good, energy 0)."""
    n_old = VT.shape[0]
    n_new = VT_new.shape[0]
    old_lo = np.array([0, old_na, old_na + old_nc, n_old])
    new_lo = np.array([0, new_na, new_na + new_nc, n_new])
    cnts = np.array([sa, sc, sd])
    S = sa + sc + sd
    surv_old = np.empty(S, np.int64)
    surv_new = np.empty(S, np.int64)
    surv_type = np.empty(S, np.int64)
    pos = 0
    for blk in range(3):
        m = 0
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                m += 1
        idx = np.empty(m, np.int64)
        m = 0
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                idx[m] = t
                m += 1
        if cnts[blk] > m:
            return 1
        chosen = select_survivors(idx, cnts[blk])
        for u in range(chosen.shape[0]):
            surv_old[pos] = chosen[u]
            surv_new[pos] = new_lo[blk] + u
            surv_type[pos] = blk
            pos += 1
    VT_new[:, :] = 1
    for t in range(n_new):
        VT_new[t, t] = 0
    for u in range(S):
        for v in range(S):
            if u != v:
                VT_new[surv_new[u], surv_new[v]] = VT[surv_old[u], surv_old[v]]
    bad = check_remap_fs(VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts)
    for u in range(S):
        if starved[surv_old[u]]:
            bad += 1
    stats[29] += S * (S - 1)
    for u in range(S):
        g_sum = 0
        for v in range(S):
            if u != v:
                g_sum += VT_new[surv_new[u], surv_new[v]]
        if surv_type[u] == 1:
            stats[30] += g_sum
            stats[33] += S - 1
        elif surv_type[u] == 2:
            stats[31] += g_sum
            stats[34] += S - 1
        else:
            stats[32] += g_sum
            stats[35] += S - 1
    for t in range(n_new):
        Ecar_new[t] = 0.0
    for u in range(S):
        Ecar_new[surv_new[u]] = Epost[surv_old[u]]
    bad += check_energy_transfer(Epost, Ecar_new, surv_old, surv_new)
    if bad > 0:
        stats[0] += bad
    return bad


def run_fs(q, o, e, a, mu, start, arm, seed, gens=2000, n=N, k=K, b=B, c=C, s=S, heartbeat=None, every=100, pe=1.0,
           r=1.0, memory=True, lam=0.5, kappa=4.0, food=0, starve=True, theta=1.0, return_state=False):
    """Free-space run (see the module docstring); n is the capacity K and the starting size. return_state (tests):
    also return the final views and carried energies."""
    if not (np.isfinite(lam) and 0.0 <= lam < 1.0) or s * c / (1.0 - lam) >= 1.0:
        raise ValueError("fitness could become non-positive")
    if not (memory and starve and np.isfinite(kappa) and kappa > 0.0 and np.isfinite(theta) and theta <= kappa):
        raise ValueError("free space needs memory, starvation, a finite birth cost kappa > 0 and theta <= kappa")
    if int(food) != food or food <= 0:
        raise ValueError("free space needs food (a positive integer number of units)")
    if r != 0.5:
        raise ValueError("free space keeps half the population (r = 0.5)")
    if not (0.0 <= pe <= 1.0 and 0.0 < o <= 1.0 and 0.0 <= e < 1.0 and 0.0 <= a < 0.5 and 0.0 <= mu < 1.0) or n < 3:
        raise ValueError("bad parameters")
    xc, xd, xa = start
    if abs(xc + xd + xa - 1.0) > 1e-9:
        raise ValueError("start shares must sum to 1")
    cap = int(n)
    _seed(seed)
    stats, stats_g1 = np.zeros(NST), np.zeros(NST)
    counts = np.zeros((gens + 1, 3), np.int64)
    audit = np.zeros((gens, 13), np.int64)
    na, nc = int(round(xa * cap)), int(round(xc * cap))
    nn = cap
    counts[0] = na, nc, nn
    VT = np.ones((nn, nn), np.uint8)
    Ecar = np.zeros(nn)
    esum = np.zeros(3)
    bhist = np.zeros((gens, 3, 6), np.int64)
    fhist = np.zeros((gens, 3, 3), np.int64)
    fdhist = np.zeros((gens, 3), np.int64)
    svhist = np.zeros((gens, 4), np.int64)
    fshist = np.zeros((gens, NFS), np.int64)
    extinct_at = -1
    for g in range(gens):
        if extinct_at < 0:
            st = stats_g1 if g == 0 else stats
            Erep = np.zeros(nn)
            births = np.zeros(nn, np.int64)
            cost = (np.zeros(nn), np.zeros(nn, np.int64), np.zeros(nn, np.int64), fhist[g], np.zeros(nn, np.int64),
                    int(food), fdhist[g], np.zeros(nn, np.bool_), float(theta), svhist[g], fshist[g])
            new_na, new_nc, new_n = generation_fs(na, nc, cap, k, b, c, q, o, e, a, s, float(mu), arm, st, audit[g],
                                                  VT, g == 0, float(pe), g == 0, float(lam), Ecar, Erep, esum,
                                                  births, bhist[g], float(kappa), cost)
            if new_n < 3:                          # extinct at state g + 1: no remap, no further draws
                extinct_at = g + 1
                na, nc, nn = 0, 0, 0
            else:
                sc_, sd_, sa_ = audit[g, 10], audit[g, 11], audit[g, 12]
                VT_new = np.ones((new_n, new_n), np.uint8)
                Ecar_new = np.zeros(new_n)
                if remap_fs(VT, VT_new, na, nc, new_na, new_nc, sa_, sc_, sd_, stats, cost[0], Ecar_new,
                            cost[7]) > 0:
                    raise ValueError("survivor-memory check failed")
                VT, Ecar = VT_new, Ecar_new
                na, nc, nn = new_na, new_nc, new_n
            fshist[g, 9] = cap - nn
        counts[g + 1] = na, nc, nn
        if heartbeat is not None and ((g + 1) % every == 0 or g + 1 == gens):
            heartbeat(g + 1)
    if return_state:
        return counts, audit, stats, stats_g1, esum, bhist, fhist, fdhist, svhist, fshist, extinct_at, VT, Ecar
    return counts, audit, stats, stats_g1, esum, bhist, fhist, fdhist, svhist, fshist, extinct_at


# ---------------------------------------------------------------- rung 10: movement in space

NSP = 7    # sphist columns: skipped turns by ALLC, DISC, ALLD donors; placement tiers 1, 2, 3; moves
NAS = 5    # asshist columns: coop-focal share, defector-focal share, isolates, coop focals, defector focals
ASS_EVERY = 50


@njit(cache=True)
def tdist(c1, c2, W, H):
    """Chebyshev distance on the W x H torus."""
    dx = abs(c1 % W - c2 % W)
    dy = abs(c1 // W - c2 // W)
    dx = min(dx, W - dx)
    dy = min(dy, H - dy)
    return max(dx, dy)


@njit(cache=True)
def ring(cell, rad, W, H, out):
    """Cells within Chebyshev radius rad of cell, row-major (dy, dx from -rad), centre excluded only if rad == 1
    and exclude_centre handled by caller; returns the count. Wrap-around; duplicates impossible for rad < W/2, H/2."""
    x, y = cell % W, cell // W
    m = 0
    for dy in range(-rad, rad + 1):
        for dx in range(-rad, rad + 1):
            out[m] = ((y + dy) % H) * W + (x + dx) % W
            m += 1
    return m


@njit(cache=True)
def neighbours(cell, W, H, out):
    """The 8 Moore neighbours, row-major, centre skipped."""
    x, y = cell % W, cell // W
    m = 0
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if dx == 0 and dy == 0:
                continue
            out[m] = ((y + dy) % H) * W + (x + dx) % W
            m += 1
    return m


@njit(cache=True)
def check_grid(pos, grid):
    """Mismatches between positions and the grid: each living individual in exactly one cell, cells hold at most one,
    every occupied cell points back."""
    bad = 0
    n = pos.shape[0]
    occ = 0
    for i in range(n):
        if pos[i] < 0 or pos[i] >= grid.shape[0] or grid[pos[i]] != i:
            bad += 1
    for c2 in range(grid.shape[0]):
        if grid[c2] >= 0:
            occ += 1
            if grid[c2] >= n or pos[grid[c2]] != c2:
                bad += 1
    if occ != n:
        bad += 1
    return bad


@njit(cache=True)
def check_move(grid, frm, to, W, H):
    """1 if a move from cell frm to cell to is not a single step into an empty cell."""
    return 1 if (grid[to] >= 0 or tdist(frm, to, W, H) != 1) else 0


@njit(cache=True)
def check_survivor_cells(pos, pos_old, s_old, s_new):
    """Number of survivors whose cell differs from their state-g cell (before movement)."""
    bad = 0
    for u in range(s_old.shape[0]):
        if pos[s_new[u]] != pos_old[s_old[u]]:
            bad += 1
    return bad


@njit(cache=True)
def check_routing(parent, births_blk_of_parent, new_lo, mut_row, old_lo):
    """Mismatches of the source -> destination mutation matrix: for each source strategy, the offspring placed in
    each destination block must equal the non-mutants (own block) and rung 9's transfer counts."""
    m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mut_row[0], mut_row[1], mut_row[2], mut_row[3], mut_row[4], mut_row[5]
    tally = np.zeros((3, 3), np.int64)             # [source block, destination block]
    for t in range(parent.shape[0]):
        if parent[t] >= 0:
            sb = 0 if parent[t] < old_lo[1] else (1 if parent[t] < old_lo[2] else 2)
            db = 0 if t < new_lo[1] else (1 if t < new_lo[2] else 2)
            tally[sb, db] += 1
    off = np.zeros(3, np.int64)
    for sb in range(3):
        off[sb] = tally[sb].sum()
    exp = np.zeros((3, 3), np.int64)
    exp[1, 1] = off[1] - m_c                         # ALLC (block 1)
    exp[1, 2] = c_to_d
    exp[1, 0] = m_c - c_to_d
    exp[2, 2] = off[2] - m_d                         # DISC (block 2)
    exp[2, 1] = d_to_c
    exp[2, 0] = m_d - d_to_c
    exp[0, 0] = off[0] - m_a                         # ALLD (block 0)
    exp[0, 1] = a_to_c
    exp[0, 2] = m_a - a_to_c
    bad = 0
    for i in range(3):
        for j in range(3):
            if tally[i, j] != exp[i, j]:
                bad += 1
    return bad


@njit(cache=True)
def pick_recipient(i, pos, grid, W, H, nb):
    """Recipient of donor i: uniform among the occupied Moore neighbours (one randint even if only one); -1 (no draw)
    if all 8 are empty."""
    neighbours(pos[i], W, H, nb)
    m = 0
    for u in range(8):
        if grid[nb[u]] >= 0:
            m += 1
    if m == 0:
        return -1
    x = np.random.randint(0, m)
    for u in range(8):
        if grid[nb[u]] >= 0:
            if x == 0:
                return grid[nb[u]]
            x -= 1
    return -1


@njit(cache=True)
def check_recipient(i, j, pos, grid, W, H, nb):
    """Mismatches of one turn's recipient rule: j within distance 1 of i and j != i; a skip (j = -1) only if all 8
    neighbouring cells are empty."""
    if j < 0:
        neighbours(pos[i], W, H, nb)
        for u in range(8):
            if grid[nb[u]] >= 0:
                return 1
        return 0
    if j == i or tdist(pos[i], pos[j], W, H) != 1:
        return 1
    return 0


@njit(cache=True)
def draw_masks_local(n, i, j, o, a, until_flip, observed, flip, pe, emp, pos, grid, W, H, nb):
    """Local observation (rung 11): candidates are the occupants of donor i's 8 neighbouring cells (row-major) other
    than recipient j; each observes iff random() < o. Flip and empathy loops as draw_masks. Returns (gap, candidates,
    observations)."""
    for w in range(n):
        observed[w] = False
        flip[w] = False
        emp[w] = False
    neighbours(pos[i], W, H, nb)
    cand = 0
    nobs = 0
    for u in range(8):
        w = grid[nb[u]]
        if w >= 0 and w != j:
            cand += 1
            if np.random.random() < o:
                observed[w] = True
                nobs += 1
    if a > 0.0:
        for w in range(n):
            if observed[w]:
                if until_flip == 0:
                    flip[w] = True
                    until_flip = _geom(a)
                else:
                    until_flip -= 1
    for w in range(n):
        if observed[w]:
            emp[w] = np.random.random() < pe
    return until_flip, cand, nobs


@njit(cache=True)
def check_observers(i, j, observed, cand, nobs, pos, grid, W, H, nb):
    """Mismatches of one completed encounter's local observation: observers within distance 1 of donor i, not i or j;
    candidates = occupied neighbouring cells of i minus one (j), at most 7; observation count matches the mask."""
    bad = 0
    n = observed.shape[0]
    cnt = 0
    for w in range(n):
        if observed[w]:
            cnt += 1
            if w == i or w == j or tdist(pos[i], pos[w], W, H) != 1:
                bad += 1
    if cnt != nobs or nobs > cand:
        bad += 1
    neighbours(pos[i], W, H, nb)
    occ = 0
    for u in range(8):
        if grid[nb[u]] >= 0:
            occ += 1
    if cand != occ - 1 or cand > 7 or cand < 0:
        bad += 1
    return bad


@njit(cache=True)
def check_candidates(pos, grid, W, H, k, cand_total):
    """Generation check (ro = 1): candidates = k * sum_i max(d_i - 1, 0), d_i the occupied neighbouring cells of i."""
    nb = np.empty(8, np.int64)
    tot = 0
    for i in range(pos.shape[0]):
        neighbours(pos[i], W, H, nb)
        d = 0
        for u in range(8):
            if grid[nb[u]] >= 0:
                d += 1
        if d > 1:
            tot += d - 1
    return 0 if k * tot == cand_total else 1


@njit(cache=True)
def intends_help(i, j, z, is_disc, is_allc, consult_u, q, VT):
    """Rung 13: independent recomputation of a donor's intent before the act (pre-assessment views)."""
    if is_disc[i]:
        if consult_u < q:
            t = z if z >= 0 else j
            return VT[t, i] == 1
        return True
    return is_allc[i]


@njit(cache=True)
def check_share_act(intends, unable, fail_orig, e, helped, exec_delta, s_i0, s_j0, s_i1, s_j1, c, b, k):
    """Mismatches of one act under sharing (PREREGISTRATION.md, action rule and transfer)."""
    bad = 0
    if unable != (intends and s_i0 < c / k):
        bad += 1
    exp_failed = intends and (unable or fail_orig < e)
    exp_helped = intends and not exp_failed
    if helped != exp_helped:
        bad += 1
    if exec_delta != (1.0 if exp_failed else 0.0):
        bad += 1
    if helped:
        if s_i0 < c / k or s_i1 != s_i0 - c / k or s_j1 != s_j0 + b / k:
            bad += 1
    elif s_i1 != s_i0 or s_j1 != s_j0:
        bad += 1
    if not (np.isfinite(s_i1) and np.isfinite(s_j1)) or s_i1 < 0.0 or s_j1 < 0.0:
        bad += 1
    return bad


@njit(cache=True)
def check_energy_share(net, k, lam, Ecar_before, food, Erep):
    """Mismatches: Erep (the store) finite, >= 0 and within 1e-9 of net / k + food + lam * carried energy."""
    bad = 0
    for i in range(Erep.shape[0]):
        if not np.isfinite(Erep[i]) or Erep[i] < 0.0 or \
                abs(Erep[i] - (net[i] / k + food[i] + lam * Ecar_before[i])) > 1e-9:
            bad += 1
    return bad


@njit(cache=True)
def collect(i, j, d, store, net, k, G, genes, mv_row, drawn):
    """Collect d from bystanders (module docstring). drawn: scratch array of length n (marks). Returns the unpaid
    amount."""
    n = store.shape[0]
    mv_row[0] += d
    mv_row[4] += 1
    rem = d
    left = n - 2
    for w in range(n):
        drawn[w] = 0
    drawn[i] = 1
    drawn[j] = 1
    rejects = 0
    while rem > 0.0 and left > 0:
        if rejects < 4 * n:
            w = np.random.randint(0, n)
            if drawn[w] != 0:
                rejects += 1
                continue
        else:                                           # fallback: the remaining candidates in a random order
            cand = np.empty(left, np.int64)
            m = 0
            for u in range(n):
                if drawn[u] == 0:
                    cand[m] = u
                    m += 1
            for x in range(m - 1, 0, -1):
                y = np.random.randint(0, x + 1)
                tmp = cand[x]
                cand[x] = cand[y]
                cand[y] = tmp
            for t in range(m):
                if rem <= 0.0:
                    break
                w = cand[t]
                drawn[w] = 1
                left -= 1
                x_ = min(store[w], rem)
                if x_ > 0.0:
                    store[w] -= x_
                    net[w] -= k * x_
                    rem -= x_
                    mv_row[5] += 1
                    if genes and G[w] >= 0.5:
                        mv_row[2] += x_
                    else:
                        mv_row[3] += x_
            break
        drawn[w] = 1
        left -= 1
        x_ = min(store[w], rem)
        if x_ > 0.0:
            store[w] -= x_
            net[w] -= k * x_
            rem -= x_
            mv_row[5] += 1
            if genes and G[w] >= 0.5:
                mv_row[2] += x_
            else:
                mv_row[3] += x_
    mv_row[1] += rem
    return rem


@njit(cache=True)
def check_payment(tot0, tot1, unpaid, store, di, dj, b, c, k, cfrac=1.0):
    """After a charged act: total store unchanged by the payment apart from the unpaid part of b / k - c / k, no store
    negative, helper and receiver changed by exactly -c / k and +b / k."""
    bad = 0
    d = cfrac * ((b - c) / k)
    if not (abs((tot0 - tot1) - (d - unpaid)) <= 1e-9 and 0.0 <= unpaid <= d + 1e-12):    # also catches NaN
        bad += 1
    for w in range(store.shape[0]):
        if not store[w] >= 0.0:
            bad += 1
    if abs(di + c / k) > 1e-9 or abs(dj - b / k) > 1e-9:
        bad += 1
    return bad


@njit(cache=True)
def pay_debt(w, store, net, debt, k, G, mv_row):
    """Rung 17h: w pays min(store, debt) of its debt now (store -= x, net -= k x). Returns the amount paid."""
    s0 = store[w]
    d0 = debt[w]
    x = min(s0, d0)
    if x > 0.0:
        store[w] -= x
        net[w] -= k * x
        debt[w] -= x
        mv_row[6] += x
        if G[w] >= 0.5:
            mv_row[2] += x
        else:
            mv_row[3] += x
    if not (abs((s0 - store[w]) - x) <= 1e-12 and abs((d0 - debt[w]) - x) <= 1e-12 and store[w] >= 0.0
            and debt[w] >= 0.0 and (debt[w] <= 1e-15 or store[w] <= 1e-15)):
        raise ValueError("debt payment check failed")
    return x


@njit(cache=True)
def refusal_by_standing(bad_seen, intends, help_u, g, bg):
    """Rung 17g: a decision that standing changed: the receiver was seen in bad standing, the donor did not intend to
    help, and with the same draw it would have helped a receiver in good standing (bg <= help_u < g)."""
    return bad_seen and (not intends) and bg <= help_u and help_u < g


@njit(cache=True)
def check_refusal(s0, s1, d, unpaid):
    """After a charged refusal: the refuser's store fell by exactly d - unpaid, 0 <= unpaid <= d, and the store is not
    negative; an unpaid part only if the store is now empty."""
    bad = 0
    if not (abs((s0 - s1) - (d - unpaid)) <= 1e-12 and 0.0 <= unpaid <= d + 1e-15 and s1 >= 0.0):
        bad += 1
    if unpaid > 1e-15 and s1 > 1e-15:
        bad += 1
    return bad


@njit(cache=True)
def play_sp(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset, pos, grid, W, H, sp_row,
            ro, ob_row, share, store, un_row, genes=False, G=np.zeros(1), Bg=np.zeros(1),
            gh_row=np.zeros(NGH, np.int64), moved=False, mv_row=np.zeros(NMV), drawn=np.zeros(1, np.int64), cfrac=1.0,
            rcost=0.0, debt=np.zeros(1), rmode=0):
    """rung 9's play with encounters by proximity (see the module docstring). sp_row[0..2] count skipped turns by
    ALLC, DISC, ALLD donors."""
    n = is_disc.shape[0]
    if moved and (not share or drawn.shape[0] < n):
        raise ValueError("moved needs share and a scratch array of length n")
    net = np.zeros(n)
    if reset:
        VT[:, :] = 1
        for t in range(n):
            VT[t, t] = 0
    order = np.arange(n)
    observed = np.zeros(n, dtype=np.bool_)
    flip = np.zeros(n, dtype=np.bool_)
    emp = np.zeros(n, dtype=np.bool_)
    don_before = np.empty(n, np.uint8)
    rec_before = np.empty(n, np.uint8)
    nb = np.empty(8, np.int64)
    n_allc = 0
    n_disc = 0
    for t in range(n):
        if is_disc[t]:
            n_disc += 1
        elif is_allc[t]:
            n_allc += 1
    n_alld = n - n_allc - n_disc
    gtype = np.zeros(3)
    for t in range(n):
        ti = 1 if is_disc[t] else (0 if is_allc[t] else 2)
        rs = 0
        for w in range(n):
            if w != t:
                rs += VT[t, w]
        gtype[ti] += rs
    until_flip = _geom(a) if a > 0.0 else -1
    ef_gen0 = stats[13]
    ord_fail = 0
    un0 = un_row[0] + un_row[1] + (gh_row[4] if genes else 0)
    if rcost > 0.0:                                                     # rung 17h: debts paid from the new store
        if debt.shape[0] != n:
            raise ValueError("debt needs one entry per individual")
        for w in range(n):
            if debt[w] > 0.0:
                pay_debt(w, store, net, debt, k, G, mv_row)
    for _ in range(k):
        for x in range(n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = order[x]
            order[x] = order[y]
            order[y] = tmp
        for idx in range(n):
            i = order[idx]
            j = pick_recipient(i, pos, grid, W, H, nb)
            if check_recipient(i, j, pos, grid, W, H, nb) > 0:
                raise ValueError("recipient check failed")
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            if j < 0:
                sp_row[0 if ti == 0 else (1 if ti == 1 else 2)] += 1
                continue
            consulted = False
            help_u = 1.0
            if genes:                                                   # rung 17a: every donor may consult
                consult_u = np.random.random()
                consulted = consult_u < q
                z = _other(n, i, j) if (arm == SHUFFLED and consulted) else -1
                help_u = np.random.random()
            else:
                consult_u = np.random.random() if is_disc[i] else 1.0
                z = _other(n, i, j) if (arm == SHUFFLED and is_disc[i] and consult_u < q) else -1
            fail_u = np.random.random() if e > 0.0 else 1.0
            fail_orig = fail_u
            unable = False
            it_ = False
            bad_seen = False
            if genes:
                pr = G[i]
                if consulted:
                    tv = VT[z, i] if z >= 0 else VT[j, i]
                    if tv == 0:
                        pr = Bg[i]
                        bad_seen = True
                it_ = help_u < pr
                if it_ != gene_intends(i, j, z, G, Bg, consult_u, help_u, q, VT):
                    raise ValueError("decision check failed")
                if share and it_ and store[i] < c / k:
                    unable = True
                    fail_u = 0.0
            elif share:
                it_ = intends_help(i, j, z, is_disc, is_allc, consult_u, q, VT)
                if it_ and store[i] < c / k:
                    unable = True
                    fail_u = 0.0
            if ro == 0:
                until_flip = draw_masks(n, i, j, o, a, until_flip, observed, flip, pe, emp)
                ob_row[0] += n - 2
                for w in range(n):
                    if observed[w]:
                        ob_row[1] += 1
            else:
                until_flip, cand, nobs = draw_masks_local(n, i, j, o, a, until_flip, observed, flip, pe, emp, pos,
                                                          grid, W, H, nb)
                if check_observers(i, j, observed, cand, nobs, pos, grid, W, H, nb) > 0:
                    raise ValueError("observer check failed")
                ob_row[0] += cand
                ob_row[1] += nobs
            ef0 = stats[13]
            if genes:
                helped, dg = encounter_genes(VT, i, j, it_, consulted, fail_u, observed, flip, e, stats, don_before,
                                             rec_before, emp, gh_row)
            else:
                helped, dg = encounter(VT, i, j, is_disc, is_allc, consult_u, fail_u, z, observed, flip, q, e, arm,
                                       stats, don_before, rec_before, emp)
            if helped:
                net[i] -= c
                net[j] += b
            if share:
                si0 = store[i]
                sj0 = store[j]
                if helped:
                    store[i] -= c / k
                    store[j] += b / k
                if check_share_act(it_, unable, fail_orig, e, helped, stats[13] - ef0, si0, sj0, store[i], store[j],
                                   c, b, k) > 0:
                    raise ValueError("sharing check failed")
                if rcost > 0.0 and helped and debt[j] > 0.0:                # rung 17h: debt paid from help received
                    pay_debt(j, store, net, debt, k, G, mv_row)
                if moved and helped:
                    tot0 = 0.0
                    for w in range(n):
                        tot0 += store[w]
                    unpaid = collect(i, j, cfrac * ((b - c) / k), store, net, k, G, genes, mv_row, drawn)
                    tot1 = 0.0
                    for w in range(n):
                        tot1 += store[w]
                    if check_payment(tot0, tot1, unpaid, store, store[i] - si0, store[j] - sj0, b, c, k, cfrac) > 0:
                        raise ValueError("payment check failed")
                if rcost > 0.0 and (refusal_by_standing(bad_seen, it_, help_u, G[i], Bg[i]) if rmode == 0
                                    else bad_seen):                 # rung 17g; rung 17i: rmode 1 charges every meeting seen bad
                    d_ = rcost * (c / k)
                    s0_ = store[i]
                    x_ = min(store[i], d_)
                    store[i] -= x_
                    net[i] -= k * x_
                    mv_row[0] += d_
                    debt[i] += d_ - x_                                      # rung 17h: the rest becomes a debt
                    mv_row[4] += 1
                    if x_ > 0.0:
                        mv_row[5] += 1
                        if G[i] >= 0.5:
                            mv_row[2] += x_
                        else:
                            mv_row[3] += x_
                    if check_refusal(s0_, store[i], d_, d_ - x_) > 0 or not debt[i] >= 0.0:
                        raise ValueError("refusal charge check failed")
                if unable:
                    if genes and ti == 2:
                        gh_row[4] += 1
                    else:
                        un_row[0 if is_allc[i] else 1] += 1
                elif it_ and fail_orig < e:
                    ord_fail += 1
            gtype[ti] += dg
            if gen1:
                stats[22] += gtype[0]
                stats[23] += (n - 1) * n_allc
                stats[24] += gtype[1]
                stats[25] += (n - 1) * n_disc
                stats[26] += gtype[2]
                stats[27] += (n - 1) * n_alld
    if ro != 0 and check_candidates(pos, grid, W, H, k, ob_row[0]) > 0:
        raise ValueError("candidate check failed")
    if share and stats[13] - ef_gen0 != (un_row[0] + un_row[1] + (gh_row[4] if genes else 0) - un0) + ord_fail:
        raise ValueError("sharing check failed (unable counters differ from the execution failures)")
    return net


@njit(cache=True)
def hunt_p(w, th, ta):
    return 0.0 if w <= 0 else w ** ta / (w ** ta + th ** ta)


@njit(cache=True)
def play_team(G, Bg, k, q, o, e, a, arm, VT, pos, grid, W, H, store, tn, th, ta, tV, tc, tph, t_row):
    """Rung 20a: team hunting (module docstring). Returns net (k times each store change)."""
    n = G.shape[0]
    net = np.zeros(n)
    order = np.arange(n)
    nb = np.empty(8, np.int64)
    cand = np.empty(8, np.int64)
    team = np.empty(9, np.int64)
    worked = np.zeros(9, np.bool_)
    blk = np.empty(9, np.int64)
    for _ in range(k):
        for x in range(n - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = order[x]
            order[x] = order[y]
            order[y] = tmp
        for idx in range(n):
            i = order[idx]
            if np.random.random() >= tph:
                continue
            neighbours(pos[i], W, H, nb)
            m = 0
            for u in range(8):
                if grid[nb[u]] >= 0:
                    cand[m] = grid[nb[u]]
                    m += 1
            for x in range(m - 1, 0, -1):
                y = np.random.randint(0, x + 1)
                tmp = cand[x]
                cand[x] = cand[y]
                cand[y] = tmp
            if m > 0:                                               # relatedness, candidates (before choice)
                sg = 0.0
                for u in range(m):
                    sg += G[cand[u]]
                gb = sg / m
                t_row[7] += 1
                t_row[8] += G[i]
                t_row[9] += gb
                t_row[10] += G[i] * gb
                t_row[11] += G[i] * G[i]
            team[0] = i
            ts = 1
            for u in range(m):
                if ts >= tn:
                    break
                w = cand[u]
                ok = True
                if arm != NOCHOICE and np.random.random() < q:
                    if arm == SHUFFLED:
                        z = _other(n, i, w)
                        tv = VT[z, i]
                    else:
                        tv = VT[w, i]
                    if tv == 0:
                        t_row[5] += 1
                        if np.random.random() < Bg[i]:
                            t_row[14] += 1
                        else:
                            ok = False
                            t_row[4] += 1
                if ok:
                    team[ts] = w
                    ts += 1
            if ts > 1:                                              # relatedness, accepted team-mates
                sg = 0.0
                for u in range(1, ts):
                    sg += G[team[u]]
                gb = sg / (ts - 1)
                t_row[15] += 1
                t_row[16] += G[i]
                t_row[17] += gb
                t_row[18] += G[i] * gb
                t_row[19] += G[i] * G[i]
            nw = 0
            for u in range(ts):
                mbr = team[u]
                worked[u] = False
                if np.random.random() < G[mbr]:
                    if store[mbr] < tc / k:
                        t_row[6] += 1
                    elif not (e > 0.0 and np.random.random() < e):
                        worked[u] = True
                        s0 = store[mbr]
                        store[mbr] -= tc / k
                        net[mbr] -= tc
                        if not (store[mbr] >= 0.0 and abs((s0 - store[mbr]) - tc / k) <= 1e-12):
                            raise ValueError("effort payment check failed")
                        nw += 1
            t_row[0] += 1
            t_row[1] += ts
            t_row[2] += nw
            if np.random.random() < hunt_p(nw, th, ta):
                t_row[3] += 1
                t_row[13] += tV / k
                for u in range(ts):
                    store[team[u]] += tV / (k * ts)
                    net[team[u]] += tV / ts
            # observation by the occupants of the leader's 3 x 3 block
            blk[0] = i
            nbk = 1
            for u in range(8):
                if grid[nb[u]] >= 0:
                    blk[nbk] = grid[nb[u]]
                    nbk += 1
            for u in range(ts):
                mbr = team[u]
                for v in range(nbk):
                    w = blk[v]
                    if w == mbr:
                        continue
                    if np.random.random() < o:
                        good = worked[u]
                        if a > 0.0 and np.random.random() < a:
                            good = not good
                        VT[mbr, w] = 1 if good else 0
    for w in range(n):
        if not (np.isfinite(store[w]) and store[w] >= 0.0):
            raise ValueError("team store check failed")
    return net


@njit(cache=True)
def located_food(stock, fcap, F, pos, food, B, H, D):
    """Rung 12: F units on random cells (capped stock), then each living individual (ascending index) eats its cell's
    stock. Fills B (stock before), H (hits per cell), D (stock before eating). Returns the units lost to the cap."""
    cap = stock.shape[0]
    for c2 in range(cap):
        B[c2] = stock[c2]
        H[c2] = 0
    lost = 0
    for u in range(F):
        c2 = np.random.randint(0, cap)
        H[c2] += 1
        if stock[c2] < fcap:
            stock[c2] += 1
        else:
            lost += 1
    for c2 in range(cap):
        D[c2] = stock[c2]
    for i in range(pos.shape[0]):
        food[i] = stock[pos[i]]
        stock[pos[i]] = 0
    return lost


@njit(cache=True)
def check_located(stock, fcap, pos, grid, food, B, H, D, lost):
    """Mismatches of one located-food step (PREREGISTRATION.md, in-model checks)."""
    bad = 0
    exp_lost = 0
    for c2 in range(stock.shape[0]):
        x = B[c2] + H[c2]
        if D[c2] != min(fcap, x):
            bad += 1
        if x > fcap:
            exp_lost += x - fcap
        if B[c2] < 0 or B[c2] > fcap or stock[c2] < 0 or stock[c2] > fcap:
            bad += 1
        if grid[c2] >= 0:
            if stock[c2] != 0:
                bad += 1
        elif stock[c2] != D[c2]:
            bad += 1
    if exp_lost != lost:
        bad += 1
    for i in range(pos.shape[0]):
        if food[i] != D[pos[i]] or grid[pos[i]] != i:
            bad += 1
    return bad


@njit(cache=True)
def check_stock_kept(before, after):
    """Mismatches between the stock array before and after a transition's remap and spatial step (must be equal)."""
    bad = 0
    if before.shape[0] != after.shape[0]:
        return 1
    for c2 in range(before.shape[0]):
        if before[c2] != after[c2]:
            bad += 1
    return bad


@njit(cache=True)
def draw_survivors_bg(ua, uc, ud, pdeath):
    """Rung 15: survivor counts per block, Binomial(U_b, 1 - pdeath), in the order ALLD, ALLC, DISC."""
    r = 1.0 - pdeath
    sa = np.random.binomial(ua, r) if ua > 0 else 0
    sc = np.random.binomial(uc, r) if uc > 0 else 0
    sd = np.random.binomial(ud, r) if ud > 0 else 0
    return sa, sc, sd


@njit(cache=True)
def check_starve_bg(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd):
    """As check_starve, with the survivor rule 0 <= S_b <= U_b per block (no target)."""
    bad = 0
    ca, cc, cd = 0, 0, 0
    for i in range(Erep.shape[0]):
        if starved[i] != (Erep[i] < theta):
            bad += 1
        if not starved[i]:
            if i < n_alld:
                ca += 1
            elif i < n_alld + n_allc:
                cc += 1
            else:
                cd += 1
    if (ca, cc, cd) != (ua, uc, ud):
        bad += 1
    if sa < 0 or sc < 0 or sd < 0 or sa > ua or sc > uc or sd > ud:
        bad += 1
    return bad


@njit(cache=True)
def located_catch(stock, S, F, pos, food, B, H, D):
    """Rung 16a: F / S catches of S units on random cells (kept only on a cell with stock 0), then each living
    individual (ascending index) eats its cell's stock. Fills B, H, D; returns the units lost."""
    cap = stock.shape[0]
    for c2 in range(cap):
        B[c2] = stock[c2]
        H[c2] = 0
    lost = 0
    for u in range(F // S):
        c2 = np.random.randint(0, cap)
        H[c2] += 1
        if stock[c2] == 0:
            stock[c2] = S
        else:
            lost += S
    for c2 in range(cap):
        D[c2] = stock[c2]
    for i in range(pos.shape[0]):
        food[i] = stock[pos[i]]
        stock[pos[i]] = 0
    return lost


@njit(cache=True)
def check_catch(stock, S, F, pos, grid, food, B, H, D, lost):
    """Mismatches of one catch step (PREREGISTRATION.md, in-model checks)."""
    bad = 0
    exp_lost = 0
    hs = 0
    for c2 in range(stock.shape[0]):
        if H[c2] < 0:
            bad += 1
        hs += H[c2]
        if B[c2] != 0 and B[c2] != S:
            bad += 1
        if D[c2] != 0 and D[c2] != S:
            bad += 1
        if stock[c2] != 0 and stock[c2] != S:
            bad += 1
        if B[c2] > 0:
            exp_d = B[c2]
            kept = 0
        elif H[c2] > 0:
            exp_d = S
            kept = 1
        else:
            exp_d = 0
            kept = 0
        if D[c2] != exp_d:
            bad += 1
        exp_lost += S * (H[c2] - kept)
        if grid[c2] >= 0:
            if stock[c2] != 0:
                bad += 1
        elif stock[c2] != D[c2]:
            bad += 1
    if hs != F // S or exp_lost != lost:
        bad += 1
    for i in range(pos.shape[0]):
        if food[i] != D[pos[i]] or grid[pos[i]] != i:
            bad += 1
    return bad




@njit(cache=True)
def gene_intends(i, j, z, G, Bg, consult_u, help_u, q, VT):
    """Rung 17a: independent recomputation of a donor's intent from its draws and pre-act views."""
    p = G[i]
    if consult_u < q:
        t = z if z >= 0 else j
        if VT[t, i] == 0:
            p = Bg[i]
    return help_u < p


@njit(cache=True)
def gene_class(g, b):
    """0 discriminator (g - b >= 0.5), else 1 unconditional (g >= 0.5 and b >= 0.5), else 2 defector (g < 0.5),
    else 3 other."""
    if g - b >= 0.5:
        return 0
    if g >= 0.5 and b >= 0.5:
        return 1
    if g < 0.5:
        return 2
    return 3


@njit(cache=True)
def gene_stats(G, Bg, row):
    n = G.shape[0]
    for u in range(NGS):
        row[u] = 0.0
    for i in range(n):
        row[0] += G[i]
        row[1] += Bg[i]
        row[2 + gene_class(G[i], Bg[i])] += 1.0
    for u in range(NGS):
        row[u] /= n


@njit(cache=True)
def check_standing_genes(VT, i, helped, observed, flip, emp, rec_before):
    """Rung 17a's generalized standing rule for any donor: each observer's new view of donor i is good iff (helped or
    the recipient was bad in the observer's (empathy: the donor's) pre-act view) XOR flip. Returns violations."""
    bad = 0
    for w in range(VT.shape[0]):
        if not observed[w]:
            continue
        view_good = (rec_before[i] == 1) if emp[w] else (rec_before[w] == 1)
        exp_bad = (not helped) and view_good
        if (VT[i, w] == 0) != (exp_bad != flip[w]):
            bad += 1
    return bad


@njit(cache=True)
def encounter_genes(VT, i, j, intends, consulted, fail_u, observed, flip, e, stats, don_before, rec_before, emp,
                    gh_row):
    """Rung 17a encounter given the intent: counters, rung 16a's assessment (apply_act / check_act) and the
    generalized standing sanity rule for every donor. Returns (helped, delta of good views of i)."""
    n = VT.shape[0]
    stats[2] += 1.0
    if consulted:
        stats[4] += 1.0
        gh_row[2] += 1
    if intends:
        gh_row[5] += 1
    else:
        stats[21] += 1.0
        gh_row[3] += 1
    failed = intends and fail_u < e
    helped = intends and not failed
    if failed:
        stats[13] += 1.0
        gh_row[7] += 1
    if helped:
        stats[3] += 1.0
        gh_row[6] += 1
    g_before = 0
    for w in range(n):
        don_before[w] = VT[i, w]
        rec_before[w] = VT[j, w]
        g_before += VT[i, w]
    cnt = apply_act(VT, i, j, helped, observed, flip, False, emp)
    stats[7] += cnt
    mism = check_act(VT, i, j, helped, observed, flip, False, don_before, rec_before, emp)
    stats[0] += mism
    if mism > 0:
        raise ValueError("stored-view check failed")
    g_after = 0
    for w in range(n):
        g_after += VT[i, w]
        if not observed[w]:
            continue
        if flip[w]:
            stats[8] += 1.0
        if emp[w]:
            stats[28] += 1.0
    viol = check_standing_genes(VT, i, helped, observed, flip, emp, rec_before)
    if viol > 0:
        stats[1] += viol
        raise ValueError("generalized standing sanity rule violated")
    return helped, g_after - g_before


@njit(cache=True)
def check_genes(Gold, Bold, Gnew, Bnew, s_old, s_new, parent, mutflag, nm, mu_u, stg, stb, mu_g):
    """Mismatches: genes in [0, 1]; survivors unchanged; offspring flags = (mu_u < mu_g); non-mutant offspring equal to
    the parent; each mutant = clip(parent + recorded step) for g and b; mutant count."""
    bad = 0
    for t in range(Gnew.shape[0]):
        if parent[t] >= 0:
            if mutflag[t] != (mu_u[t] < mu_g):
                bad += 1
            if mutflag[t]:
                eg = min(1.0, max(0.0, Gold[parent[t]] + stg[t]))
                eb = min(1.0, max(0.0, Bold[parent[t]] + stb[t]))
                if Gnew[t] != eg or Bnew[t] != eb:
                    bad += 1
    for t in range(Gnew.shape[0]):
        if not (0.0 <= Gnew[t] <= 1.0 and 0.0 <= Bnew[t] <= 1.0):
            bad += 1
    for u in range(s_old.shape[0]):
        if Gnew[s_new[u]] != Gold[s_old[u]] or Bnew[s_new[u]] != Bold[s_old[u]] or mutflag[s_new[u]]:
            bad += 1
    m = 0
    for t in range(Gnew.shape[0]):
        if mutflag[t]:
            m += 1
            if parent[t] < 0:
                bad += 1
        elif parent[t] >= 0 and (Gnew[t] != Gold[parent[t]] or Bnew[t] != Bold[parent[t]]):
            bad += 1
    if m != nm:
        bad += 1
    return bad


@njit(cache=True)
def generation_sp(n_alld, n_allc, cap, k, b, c, q, o, e, a, s, mu, arm, stats, audit_row, VT, gen1, pe, reset,
                  lam, Ecar, Erep, esum, births, bh_row, kappa, cost, pos, grid, W, H, sp_row, ro, ob_row,
                  fcap, stock, fo_row, share, un_row, pdeath=-1.0, catch=0, genes=False, G=np.zeros(1),
                  Bg=np.zeros(1), gh_row=np.zeros(NGH, np.int64), moved=False, mv_row=np.zeros(NMV), cfrac=1.0,
                  rcost=0.0, debt=np.zeros(1), rmode=0, team=False, tpar=np.zeros(6), t_row=np.zeros(NTM)):
    """rung 9's generation_fs with play_sp in place of play; everything after play is rung 9's code (copied)."""
    Epost, budget, funded, fh_row, food, F, fd_row, starved, theta, sv_row, fs_row = cost
    n = VT.shape[0]
    is_disc = np.ones(n, dtype=np.bool_)
    is_disc[:n_alld + n_allc] = False
    is_allc = np.zeros(n, dtype=np.bool_)
    is_allc[n_alld:n_alld + n_allc] = True
    enc0 = stats[2]
    if not share:
        net = play_sp(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset, pos, grid, W, H,
                      sp_row, ro, ob_row, False, Erep, un_row, genes, G, Bg, gh_row)
        audit_row[9] = stats[2] - enc0
        if fcap == 0:
            draw_food(n, F, food)
            if check_food(food, F) > 0:
                raise ValueError("food check failed")
            fo_row[1] = F
        else:
            cap_ = stock.shape[0]
            Bc = np.empty(cap_, np.int64)
            Hc = np.empty(cap_, np.int64)
            Dc = np.empty(cap_, np.int64)
            lost = located_food(stock, fcap, F, pos, food, Bc, Hc, Dc)
            if check_located(stock, fcap, pos, grid, food, Bc, Hc, Dc, lost) > 0:
                raise ValueError("located-food check failed")
            eaten = 0
            for i in range(n):
                eaten += food[i]
            st_ = 0
            for c2 in range(cap_):
                st_ += stock[c2]
            fo_row[0] = lost
            fo_row[1] = eaten
            fo_row[2] = st_
        for i in range(n):
            Erep[i] = net[i] / k + food[i] + lam * Ecar[i]
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            fd_row[ti] += food[i]
        if check_energy_food(net, k, lam, Ecar, food, Erep, c) > 0:
            raise ValueError("energy check failed")
    else:
        cap_ = stock.shape[0]
        Bc = np.empty(cap_, np.int64)
        Hc = np.empty(cap_, np.int64)
        Dc = np.empty(cap_, np.int64)
        if catch == 0:
            lost = located_food(stock, fcap, F, pos, food, Bc, Hc, Dc)   # eat first (rung 13)
            if check_located(stock, fcap, pos, grid, food, Bc, Hc, Dc, lost) > 0:
                raise ValueError("located-food check failed")
        else:                                                           # rung 16a: catches of size catch
            lost = located_catch(stock, catch, F, pos, food, Bc, Hc, Dc)
            if check_catch(stock, catch, F, pos, grid, food, Bc, Hc, Dc, lost) > 0:
                raise ValueError("located-food check failed (catches)")
        eaten = 0
        for i in range(n):
            eaten += food[i]
        st_ = 0
        for c2 in range(cap_):
            st_ += stock[c2]
        fo_row[0] = lost
        fo_row[1] = eaten
        fo_row[2] = st_
        for i in range(n):
            Erep[i] = food[i] + lam * Ecar[i]                                  # the store before play
        if team:                                                        # rung 20a: team hunting
            if reset:
                VT[:, :] = 1
                for t_ in range(n):
                    VT[t_, t_] = 0
            net = play_team(G, Bg, k, q, o, e, a, arm, VT, pos, grid, W, H, Erep, int(tpar[0]), tpar[1], tpar[2],
                            tpar[3], tpar[4], tpar[5], t_row)
        else:
            net = play_sp(is_disc, is_allc, k, b, c, q, o, e, a, arm, stats, VT, gen1, pe, reset, pos, grid, W, H,
                          sp_row, ro, ob_row, True, Erep, un_row, genes, G, Bg, gh_row, moved, mv_row,
                          np.zeros(n, np.int64), cfrac, rcost, debt, rmode)
        audit_row[9] = stats[2] - enc0
        for i in range(n):
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            fd_row[ti] += food[i]
        if check_energy_share(net, k, lam, Ecar, food, Erep) > 0:
            raise ValueError("energy check failed")
    for i in range(n):
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        esum[ti] += Erep[i]
    f = 1.0 + s * Erep
    for i in range(n):
        if not np.isfinite(f[i]) or f[i] <= 0.0:
            raise ValueError("energy check failed")
    ua, uc, ud = 0, 0, 0
    for i in range(n):
        starved[i] = Erep[i] < theta
        if not starved[i]:
            if i < n_alld:
                ua += 1
            elif i < n_alld + n_allc:
                uc += 1
            else:
                ud += 1
        else:
            ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
            sv_row[ti] += 1
    U = ua + uc + ud
    if pdeath < 0.0:
        T = n // 2
        if U > T:                                 # uniform among the non-starved
            sa, sc, sd = draw_survivors(ua, uc, U, T)
        else:                                     # every non-starved individual survives, no draw
            sa, sc, sd = ua, uc, ud
        if check_starve(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd, T) > 0:
            raise ValueError("starvation check failed")
    else:                                         # rung 15: no target, binomial survival per block
        T = U
        sa, sc, sd = draw_survivors_bg(ua, uc, ud, pdeath)
        if check_starve_bg(Erep, starved, theta, ua, uc, ud, n_alld, n_allc, sa, sc, sd) > 0:
            raise ValueError("starvation check failed")
    S = sa + sc + sd
    V = cap - S
    sb = budgets(Erep, kappa, budget)
    n_rep = min(V, sb)                            # births only into free space, only if paid for
    unfunded = draw_parents_budget(f, n_rep, budget, births, funded)
    for i in range(n):
        Epost[i] = Erep[i] - kappa * funded[i]
    if unfunded != 0 or check_budget(budget, funded, n_rep, unfunded, Erep, Epost, kappa) > 0:
        raise ValueError("birth budget check failed")
    for i in range(n):
        if births[i] != funded[i] or (funded[i] > 0 and Epost[i] < 0.0):
            raise ValueError("birth budget check failed")
        if starved[i]:
            if theta <= kappa and budget[i] != 0:
                raise ValueError("starvation check failed")
            sv_row[3] += births[i] - funded[i]
    for i in range(n):                             # funded / unfunded / barred per strategy (ALLC, DISC, ALLD)
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        fh_row[0, ti] += funded[i]
        fh_row[1, ti] += births[i] - funded[i]
        if budget[i] == 0:
            fh_row[2, ti] += 1
    na, nc = 0, 0
    for i in range(n):
        if i < n_alld:
            na += births[i]
        elif i < n_alld + n_allc:
            nc += births[i]
    nd = n_rep - na - nc
    if check_births(births, n_alld, n_allc, n_rep, na, nc, nd) > 0:
        raise ValueError("births check failed")
    for i in range(n):
        ti = 1 if is_disc[i] else (0 if is_allc[i] else 2)
        bi = births[i] if births[i] < 4 else 4
        bh_row[ti, bi] += 1
        if births[i] > bh_row[ti, 5]:
            bh_row[ti, 5] = births[i]
    audit_row[0] = nc
    audit_row[1] = nd
    audit_row[2] = na
    nc, nd, na, m_c, m_d, m_a, c_to_d, d_to_c, a_to_c = mutate_detail(nc, nd, na, mu)
    audit_row[3] = m_c
    audit_row[4] = m_d
    audit_row[5] = m_a
    audit_row[6] = c_to_d
    audit_row[7] = d_to_c
    audit_row[8] = a_to_c
    audit_row[10] = sc
    audit_row[11] = sd
    audit_row[12] = sa
    n_next = S + n_rep
    if n_next < 0 or n_next > cap or na + sa + nc + sc > n_next:
        raise ValueError("free-space check failed")
    fs_row[0] = n
    fs_row[1] = T
    fs_row[2] = S
    fs_row[3] = V
    fs_row[4] = sb
    fs_row[5] = n_rep
    fs_row[6] = na + sa
    fs_row[7] = nc + sc
    fs_row[8] = n_next
    return na + sa, nc + sc, n_next


@njit(cache=True)
def remap_sp(VT, VT_new, old_na, old_nc, new_na, new_nc, sa, sc, sd, stats, Epost, Ecar_new, starved, s_old, s_new):
    """Copy of remap_fs that also writes the survivor mapping into s_old / s_new (length S). rung 8's remap from n_old = VT.shape[0] into n_new = VT_new.shape[0] slots: same survivor identity draws
    (partial Fisher-Yates over each block's non-starved indices, blocks ALLD, ALLC, DISC); VT_new and Ecar_new are
    filled (survivors keep views of each other and their post-cost energy; newborns all good, energy 0)."""
    n_old = VT.shape[0]
    n_new = VT_new.shape[0]
    old_lo = np.array([0, old_na, old_na + old_nc, n_old])
    new_lo = np.array([0, new_na, new_na + new_nc, n_new])
    cnts = np.array([sa, sc, sd])
    S = sa + sc + sd
    surv_old = np.empty(S, np.int64)
    surv_new = np.empty(S, np.int64)
    surv_type = np.empty(S, np.int64)
    pos = 0
    for blk in range(3):
        m = 0
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                m += 1
        idx = np.empty(m, np.int64)
        m = 0
        for t in range(old_lo[blk], old_lo[blk + 1]):
            if not starved[t]:
                idx[m] = t
                m += 1
        if cnts[blk] > m:
            return 1
        chosen = select_survivors(idx, cnts[blk])
        for u in range(chosen.shape[0]):
            surv_old[pos] = chosen[u]
            surv_new[pos] = new_lo[blk] + u
            surv_type[pos] = blk
            pos += 1
    VT_new[:, :] = 1
    for t in range(n_new):
        VT_new[t, t] = 0
    for u in range(S):
        for v in range(S):
            if u != v:
                VT_new[surv_new[u], surv_new[v]] = VT[surv_old[u], surv_old[v]]
    bad = check_remap_fs(VT, VT_new, surv_old, surv_new, surv_type, old_lo, new_lo, cnts)
    for u in range(S):
        if starved[surv_old[u]]:
            bad += 1
    stats[29] += S * (S - 1)
    for u in range(S):
        g_sum = 0
        for v in range(S):
            if u != v:
                g_sum += VT_new[surv_new[u], surv_new[v]]
        if surv_type[u] == 1:
            stats[30] += g_sum
            stats[33] += S - 1
        elif surv_type[u] == 2:
            stats[31] += g_sum
            stats[34] += S - 1
        else:
            stats[32] += g_sum
            stats[35] += S - 1
    for t in range(n_new):
        Ecar_new[t] = 0.0
    for u in range(S):
        Ecar_new[surv_new[u]] = Epost[surv_old[u]]
    bad += check_energy_transfer(Epost, Ecar_new, surv_old, surv_new)
    if bad > 0:
        stats[0] += bad
    for u in range(S):
        s_old[u] = surv_old[u]
        s_new[u] = surv_new[u]
    return bad


@njit(cache=True)
def check_forage_move(grid, stock, frm, to, W, H):
    """Rung 14: independent re-enumeration before the move. to = -1 is a stay. Returns 1 if the move is not to an empty
    neighbour with the maximum stock among the empty neighbours, or if a stay happens with an empty neighbour."""
    x, y = frm % W, frm // W
    best = -1
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if dx == 0 and dy == 0:
                continue
            c2 = ((y + dy) % H) * W + (x + dx) % W
            if grid[c2] < 0 and stock[c2] > best:
                best = stock[c2]
    if to < 0:
        return 0 if best < 0 else 1
    if grid[to] >= 0 or tdist(frm, to, W, H) != 1 or stock[to] != best:
        return 1
    return 0


@njit(cache=True)
def check_place_order(porder, parent):
    """Rung 17a2: number of violations of 'porder is a permutation of the offspring indices' (0 if correct)."""
    n_new = parent.shape[0]
    seen = np.zeros(n_new, np.int64)
    bad = 0
    for u in range(porder.shape[0]):
        t = porder[u]
        if t < 0 or t >= n_new or parent[t] < 0:
            bad += 1
        else:
            seen[t] += 1
    for t in range(n_new):
        if parent[t] >= 0 and seen[t] != 1:
            bad += 1
    return bad


@njit(cache=True)
def swap_cells(pos, grid, porder, m_off, n_new, pswap):
    """Diagnostic (set "swap"): each newborn porder[0..m_off), in that order, with probability pswap exchanges cells with
    an individual drawn uniformly from the other n_new - 1 alive (survivors and newborns). Returns the number of swaps."""
    ns = 0
    for pi in range(m_off):
        t = porder[pi]
        if np.random.random() < pswap:
            j = np.random.randint(0, n_new - 1)
            if j >= t:
                j += 1
            ca = pos[t]
            cb = pos[j]
            pos[t] = cb
            pos[j] = ca
            grid[ca] = j
            grid[cb] = t
            ns += 1
    return ns


@njit(cache=True)
def swap_cells_matched(pos, grid, porder, m_off, n_new, pswap, KG, KB, lo1, lo2):
    """Diagnostic (set "match"): as swap_cells, but each swapping newborn's partner is drawn uniformly among the others
    in its strategy block (index < lo1, < lo2, else) with the smallest (KG - KG_t)^2 + (KB - KB_t)^2; no swap if the
    block has no other member. KG, KB are indexed like pos (they move with the individual). Returns (swaps, skipped)."""
    ns = 0
    nskip = 0
    cand = np.empty(n_new, np.int64)
    for pi in range(m_off):
        t = porder[pi]
        if np.random.random() < pswap:
            bt = 0 if t < lo1 else (1 if t < lo2 else 2)
            a0 = 0 if bt == 0 else (lo1 if bt == 1 else lo2)
            a1 = lo1 if bt == 0 else (lo2 if bt == 1 else n_new)
            best = np.inf
            m = 0
            for j in range(a0, a1):
                if j == t:
                    continue
                d = (KG[j] - KG[t]) ** 2 + (KB[j] - KB[t]) ** 2
                if d < best:
                    best = d
                    m = 0
                if d == best:
                    cand[m] = j
                    m += 1
            if m == 0:
                nskip += 1
                continue
            j = cand[np.random.randint(0, m)]
            ca = pos[t]
            cb = pos[j]
            pos[t] = cb
            pos[j] = ca
            grid[ca] = j
            grid[cb] = t
            ns += 1
    return ns, nskip


@njit(cache=True)
def spatial_step(pos_old, old_na, old_nc, births, mut_row, new_na, new_nc, s_old, s_new, W, H, sp_row,
                 forage=False, stock=np.zeros(1, np.int64), fg_row=np.zeros(1, np.int64), genes=False,
                 Gold=np.zeros(1), Bold=np.zeros(1), Gnew=np.zeros(1), Bnew=np.zeros(1), mu_g=0.0, sigma=0.0,
                 gh_row=np.zeros(NGH, np.int64), rand_place=False, pdisp=0.0, pswap=0.0,
                 swapmatch=False, swstat=np.zeros(1)):
    """Mutant choice, layout of offspring, placement and movement (PREREGISTRATION.md, steps 4-6 and draws e-g).
    pos_old: cells in state g (length n_old); births: offspring per old index; mut_row: rung 9's audit columns 3..8
    (m_c, m_d, m_a, c_to_d, d_to_c, a_to_c); s_old / s_new: survivor mapping. Returns (pos_new, grid, parent, tier)
    with parent[t] = old parent index of new individual t (-1 for survivors) and tier its placement tier (0 survivor)."""
    n_old = pos_old.shape[0]
    cap = W * H
    n_new = s_old.shape[0]
    for i in range(n_old):
        n_new += births[i]
    old_lo = np.array([0, old_na, old_na + old_nc, n_old])          # blocks ALLD, ALLC, DISC
    new_lo = np.array([0, new_na, new_na + new_nc, n_new])
    # offspring lists per source strategy (0 ALLC, 1 DISC, 2 ALLD), by parent index then ordinal
    blk_of_src = np.array([1, 2, 0])                                # source ALLC is block 1, DISC block 2, ALLD 0
    m_src = np.array([mut_row[0], mut_row[1], mut_row[2]])
    first = np.array([mut_row[3], mut_row[4], mut_row[5]])
    first_dst = np.array([1, 0, 0])                                 # ALLC->DISC, DISC->ALLC, ALLD->ALLC
    second_dst = np.array([2, 2, 1])                                # ALLC->ALLD, DISC->ALLD, ALLD->DISC
    # destination strategy (0 ALLC, 1 DISC, 2 ALLD) of each new individual is given by the layout below
    parent = -np.ones(n_new, np.int64)
    tier = np.zeros(n_new, np.int64)
    # destination block fill pointers, after survivors
    fill = np.zeros(3, np.int64)
    surv_cnt = np.zeros(3, np.int64)
    for u in range(s_new.shape[0]):
        bb = 0 if s_new[u] < new_lo[1] else (1 if s_new[u] < new_lo[2] else 2)
        surv_cnt[bb] += 1
    for bb in range(3):
        fill[bb] = new_lo[bb] + surv_cnt[bb]
    # per source: list, chosen mutants, non-mutants
    lists = []
    chosen_l = []
    for src in range(3):
        bb = blk_of_src[src]
        tot = 0
        for i in range(old_lo[bb], old_lo[bb + 1]):
            tot += births[i]
        lst = np.empty(tot, np.int64)
        m = 0
        for i in range(old_lo[bb], old_lo[bb + 1]):
            for _ in range(births[i]):
                lst[m] = i
                m += 1
        lists.append(lst)
        if m_src[src] > tot:
            raise ValueError("mutant check failed")
        ids = np.arange(tot)
        ch = select_survivors(ids, m_src[src]) if tot > 0 else np.empty(0, np.int64)
        chosen_l.append(ch)
    # non-mutant offspring into their own block, by parent order
    dst_blk = np.array([1, 2, 0])                                   # strategy 0 ALLC -> block 1, 1 DISC -> 2, 2 ALLD -> 0
    for src in range(3):
        lst = lists[src]
        ch = chosen_l[src]
        is_m = np.zeros(lst.shape[0], np.bool_)
        for u in range(ch.shape[0]):
            is_m[ch[u]] = True
        bb = dst_blk[src]
        for u in range(lst.shape[0]):
            if not is_m[u]:
                parent[fill[bb]] = lst[u]
                fill[bb] += 1
    # incoming mutants per destination block, sources in order ALLC, DISC, ALLD, chosen order
    for bb in (0, 1, 2):
        for src in range(3):
            ch = chosen_l[src]
            for u in range(ch.shape[0]):
                d = first_dst[src] if u < first[src] else second_dst[src]
                if dst_blk[d] == bb:
                    parent[fill[bb]] = lists[src][ch[u]]
                    fill[bb] += 1
    for bb in range(3):
        if fill[bb] != new_lo[bb + 1]:
            raise ValueError("mutant check failed")
    # each funded offspring exactly once with its parent
    cnt = np.zeros(n_old, np.int64)
    for t in range(n_new):
        if parent[t] >= 0:
            cnt[parent[t]] += 1
    for i in range(n_old):
        if cnt[i] != births[i]:
            raise ValueError("offspring identity check failed")
    if check_routing(parent, births, new_lo, mut_row, old_lo) > 0:
        raise ValueError("mutant check failed")
    # survivors keep their cells
    grid = -np.ones(cap, np.int64)
    pos = -np.ones(n_new, np.int64)
    for u in range(s_old.shape[0]):
        if parent[s_new[u]] != -1:
            raise ValueError("offspring identity check failed")
        pos[s_new[u]] = pos_old[s_old[u]]
        grid[pos_old[s_old[u]]] = s_new[u]
    # placement in layout order (rand_place: in one Fisher-Yates order of the offspring indices, rung 17a2)
    buf = np.empty(25, np.int64)
    cand = np.empty(cap, np.int64)
    m_off = 0
    for t in range(n_new):
        if parent[t] >= 0:
            m_off += 1
    porder = np.empty(m_off, np.int64)
    m_off = 0
    for t in range(n_new):
        if parent[t] >= 0:
            porder[m_off] = t
            m_off += 1
    if rand_place:
        for x in range(m_off - 1, 0, -1):
            y = np.random.randint(0, x + 1)
            tmp = porder[x]
            porder[x] = porder[y]
            porder[y] = tmp
        if check_place_order(porder, parent) > 0:
            raise ValueError("placement order check failed")
    for pi in range(m_off):
        t = porder[pi]
        anchor = pos_old[parent[t]]
        placed = -1
        disp = pdisp > 0.0 and np.random.random() < pdisp           # rung 20a: dispersal to a random empty cell
        for rad in (1, 2):
            if disp:
                break
            mm = ring(anchor, rad, W, H, buf)
            m = 0
            for u in range(mm):
                if grid[buf[u]] < 0:
                    cand[m] = buf[u]
                    m += 1
            if m > 0:
                placed = cand[np.random.randint(0, m)]
                tier[t] = rad
                break
        if placed < 0:
            m = 0
            for c2 in range(cap):
                if grid[c2] < 0:
                    cand[m] = c2
                    m += 1
            placed = cand[np.random.randint(0, m)]
            tier[t] = 3
        if grid[placed] >= 0 or (tier[t] < 3 and tdist(anchor, placed, W, H) > tier[t]):
            raise ValueError("placement check failed")
        if tier[t] >= 2 and not disp:                                            # no closer tier had an empty cell
            mm = ring(anchor, tier[t] - 1 if tier[t] == 2 else 2, W, H, buf)
            for u in range(mm):
                if grid[buf[u]] < 0:
                    raise ValueError("placement check failed")
        pos[t] = placed
        grid[placed] = t
        sp_row[2 + tier[t]] += 1
    if check_grid(pos, grid) > 0 or check_survivor_cells(pos, pos_old, s_old, s_new) > 0:
        raise ValueError("grid check failed")
    KG = np.zeros(n_new)
    KB = np.zeros(n_new)
    pos_pre = pos.copy()
    if pswap > 0.0 and n_new > 1 and genes:                         # keys: genes before mutation (no draws)
        for u in range(s_old.shape[0]):
            KG[s_new[u]] = Gold[s_old[u]]
            KB[s_new[u]] = Bold[s_old[u]]
        for t in range(n_new):
            if parent[t] >= 0:
                KG[t] = Gold[parent[t]]
                KB[t] = Bold[parent[t]]
    if pswap > 0.0 and n_new > 1 and swapmatch:                     # diagnostic: matched exchange (set "match")
        swap_cells_matched(pos, grid, porder, m_off, n_new, pswap, KG, KB, new_lo[1], new_lo[2])
        if check_grid(pos, grid) > 0:
            raise ValueError("grid check failed (swap)")
    elif pswap > 0.0 and n_new > 1:                                 # diagnostic: cell exchange after placement
        swap_cells(pos, grid, porder, m_off, n_new, pswap)
        if check_grid(pos, grid) > 0:
            raise ValueError("grid check failed (swap)")
    if pswap > 0.0 and n_new > 1 and swstat.shape[0] >= 7:          # diagnostic counters (no draws)
        # 0 newborns, 1 individuals moved, 2 sum of their moves (Chebyshev), 3 occupied cells, 4 cells whose
        # occupant's strategy block changed, 5 sum over cells of |G key before - after|, 6 same for Bg
        swstat[0] += m_off
        swstat[3] += n_new
        for i in range(n_new):
            if pos[i] != pos_pre[i]:
                swstat[1] += 1
                swstat[2] += tdist(pos_pre[i], pos[i], W, H)
        for i in range(n_new):                                      # individual j now holds pos_pre[i]
            j = grid[pos_pre[i]]
            bi = 0 if i < new_lo[1] else (1 if i < new_lo[2] else 2)
            bj = 0 if j < new_lo[1] else (1 if j < new_lo[2] else 2)
            if bi != bj:
                swstat[4] += 1
            swstat[5] += abs(KG[j] - KG[i])
            swstat[6] += abs(KB[j] - KB[i])
    if genes:                                                       # rung 17a: inheritance and gene mutation
        for u in range(s_old.shape[0]):
            Gnew[s_new[u]] = Gold[s_old[u]]
            Bnew[s_new[u]] = Bold[s_old[u]]
        mutflag = np.zeros(n_new, np.bool_)
        mu_u = np.ones(n_new)
        stg = np.zeros(n_new)
        stb = np.zeros(n_new)
        nm = 0
        for t in range(n_new):
            if parent[t] < 0:
                continue
            Gnew[t] = Gold[parent[t]]
            Bnew[t] = Bold[parent[t]]
            gh_row[1] += 1
            mu_u[t] = np.random.random()
            if mu_u[t] < mu_g:
                mutflag[t] = True
                nm += 1
                stg[t] = np.random.normal(0.0, sigma)
                stb[t] = np.random.normal(0.0, sigma)
                Gnew[t] = min(1.0, max(0.0, Gnew[t] + stg[t]))
                Bnew[t] = min(1.0, max(0.0, Bnew[t] + stb[t]))
        gh_row[0] += nm
        if check_genes(Gold, Bold, Gnew, Bnew, s_old, s_new, parent, mutflag, nm, mu_u, stg, stb, mu_g) > 0:
            raise ValueError("gene check failed")
    # movement
    order = np.arange(n_new)
    for x in range(n_new - 1, 0, -1):
        y = np.random.randint(0, x + 1)
        tmp = order[x]
        order[x] = order[y]
        order[y] = tmp
    nb = np.empty(8, np.int64)
    fg_cells = np.empty(n_new, np.int64)
    n_fg = 0
    for idx in range(n_new):
        i = order[idx]
        neighbours(pos[i], W, H, nb)
        m = 0
        if not forage:
            for u in range(8):
                if grid[nb[u]] < 0:
                    cand[m] = nb[u]
                    m += 1
        else:
            best = -1
            for u in range(8):
                if grid[nb[u]] >= 0:
                    continue
                if stock[nb[u]] > best:
                    best = stock[nb[u]]
                    m = 0
                if stock[nb[u]] == best:
                    cand[m] = nb[u]
                    m += 1
        if m == 0:
            if forage and check_forage_move(grid, stock, pos[i], -1, W, H) > 0:
                raise ValueError("move check failed (stay with an empty neighbour)")
            continue
        c2 = cand[np.random.randint(0, m)]
        if check_move(grid, pos[i], c2, W, H) > 0:
            raise ValueError("move check failed")
        if forage:
            if check_forage_move(grid, stock, pos[i], c2, W, H) > 0:
                raise ValueError("move check failed (not a richest empty neighbour)")
            fg_row[0] += stock[c2]
            fg_cells[n_fg] = c2
            n_fg += 1
        grid[pos[i]] = -1
        grid[c2] = i
        pos[i] = c2
        sp_row[6] += 1
    if check_grid(pos, grid) > 0:
        raise ValueError("grid check failed")
    if forage:
        indep = 0
        for u in range(n_fg):
            indep += stock[fg_cells[u]]
        if indep != fg_row[0] or n_fg != sp_row[6]:
            raise ValueError("move check failed (destination food total)")
    return pos, grid, parent, tier


@njit(cache=True)
def assortment(pos, grid, n_alld, W, H, row):
    """row: cooperator-focal and defector-focal mean cooperator share among occupied neighbours (individual-weighted,
    isolates excluded), isolates, cooperator focals, defector focals. Defectors are indices < n_alld."""
    nb = np.empty(8, np.int64)
    sc, sd = 0.0, 0.0
    nc, nd, iso = 0, 0, 0
    for i in range(pos.shape[0]):
        neighbours(pos[i], W, H, nb)
        m, cc = 0, 0
        for u in range(8):
            t = grid[nb[u]]
            if t >= 0:
                m += 1
                if t >= n_alld:
                    cc += 1
        if m == 0:
            iso += 1
            continue
        if i >= n_alld:
            sc += cc / m
            nc += 1
        else:
            sd += cc / m
            nd += 1
    row[0] = sc / nc if nc > 0 else np.nan
    row[1] = sd / nd if nd > 0 else np.nan
    row[2] = iso
    row[3] = nc
    row[4] = nd


@njit(cache=True)
def imitate(G, Bg, E, pos, grid, W, H, p, scale, row, neutral=False):
    """Rung 17b imitation step (module docstring); row[0] attempts, row[1] copies. Returns check mismatches.
    neutral (set "copy"): the chosen neighbour's genes are copied whatever its energy, with no second draw."""
    n = G.shape[0]
    G0, B0 = G.copy(), Bg.copy()
    src = -np.ones(n, np.int64)
    nb = np.empty(8, np.int64)
    occ = np.empty(8, np.int64)
    for i in range(n):
        if np.random.random() >= p:
            continue
        row[0] += 1
        m = neighbours(pos[i], W, H, nb)
        k = 0
        for u in range(m):
            if grid[nb[u]] >= 0:
                occ[k] = grid[nb[u]]
                k += 1
        if k == 0:
            continue
        j = occ[np.random.randint(0, k)]
        if neutral:
            row[1] += 1
            G[i] = G0[j]
            Bg[i] = B0[j]
            src[i] = j
            continue
        d = E[j] - E[i]
        if d > 0.0:
            if np.random.random() < min(1.0, d / scale):
                row[1] += 1
                G[i] = G0[j]
                Bg[i] = B0[j]
                src[i] = j
    return check_imitation(G0, B0, G, Bg, src, pos, W, H, row)


@njit(cache=True)
def check_imitation(G0, B0, G, Bg, src, pos, W, H, row):
    """Mismatches: counters out of order; a non-copier's genes changed; a copier's genes not its source's snapshot
    pair, or the source not a Moore neighbour; copies not equal to the number of copiers."""
    n = G.shape[0]
    bad = 0
    if not (0 <= row[1] <= row[0] <= n):
        bad += 1
    nc = 0
    for i in range(n):
        j = src[i]
        if j < 0:
            if G[i] != G0[i] or Bg[i] != B0[i]:
                bad += 1
        else:
            nc += 1
            if G[i] != G0[j] or Bg[i] != B0[j] or j == i or tdist(pos[i], pos[j], W, H) != 1:
                bad += 1
    if nc != row[1]:
        bad += 1
    return bad


def run_sp(q, o, e, a, mu, start, arm, seed, grid_wh, gens=2000, n=N, k=K, b=B, c=C, s=S, heartbeat=None, every=100,
           pe=1.0, r=1.0, memory=True, lam=0.5, kappa=4.0, food=0, starve=True, theta=1.0, return_state=False, ro=0, fcap=0, share=False, forage=False, pdeath=-1.0, catch=0, genes=False, sigma=0.05, rand_place=False, imit_p=0.0, markers=False, disc_defect=False, init=None, reseed=True, moved=False, cfrac=1.0, rcost=0.0, rmode=0, team=None, pdisp=0.0, pswap=0.0, swapmatch=False, swstat=None,
           imit_neutral=False, imit_sig="post"):
    """Spatial free-space run (module docstring). grid_wh = (W, H) with W * H = n (capacity). markers = True
    (level-3 test, ../../../../level3_arises/README.md Part B): the ALLC label block starts with genes (0, 0), a
    neutral marker lineage of defectors; needs genes. disc_defect = True (calibration only, with markers): the DISC
    label block also starts with genes (0, 0), so both tagged groups are neutral and any difference between them comes
    from their block position."""
    W, H = int(grid_wh[0]), int(grid_wh[1])
    if catch != 0 and (int(catch) != catch or catch < 0 or not share or fcap <= 0 or food % catch != 0):
        raise ValueError("catch needs a positive integer size dividing the food, sharing and located food")
    if not np.isfinite(pdeath) or pdeath > 1.0:
        raise ValueError("pdeath must be finite and at most 1 (negative: rung 14's survivor target)")
    if forage and fcap <= 0:
        raise ValueError("foraging needs located food (fcap > 0)")
    if share and fcap <= 0:
        raise ValueError("sharing needs located food (fcap > 0)")
    if int(fcap) != fcap or fcap < 0:
        raise ValueError("fcap must be 0 (rung 11 food) or a positive integer cap")
    if ro not in (0, 1):
        raise ValueError("observation radius ro must be 0 (global, rung 10) or 1 (local)")
    if W * H != n or W < 5 or H < 5:
        raise ValueError("grid must have W * H = capacity and W, H >= 5")
    if not (np.isfinite(lam) and 0.0 <= lam < 1.0) or s * c / (1.0 - lam) >= 1.0:
        raise ValueError("fitness could become non-positive")
    if not (memory and starve and np.isfinite(kappa) and kappa > 0.0 and np.isfinite(theta) and theta <= kappa):
        raise ValueError("free space needs memory, starvation, a finite birth cost kappa > 0 and theta <= kappa")
    if int(food) != food or food <= 0:
        raise ValueError("free space needs food (a positive integer number of units)")
    if r != 0.5:
        raise ValueError("free space keeps half the population (r = 0.5)")
    if not (0.0 <= pe <= 1.0 and 0.0 < o <= 1.0 and 0.0 <= e < 1.0 and 0.0 <= a < 0.5 and 0.0 <= mu < 1.0) or n < 3:
        raise ValueError("bad parameters")
    if init is None:
        xc, xd, xa = start
        if abs(xc + xd + xa - 1.0) > 1e-9:
            raise ValueError("start shares must sum to 1")
    elif not genes or markers or disc_defect:
        raise ValueError("init needs genes and no start flags")
    if genes and not (np.isfinite(sigma) and sigma > 0.0):
        raise ValueError("genes need a positive finite mutation step sigma")
    if not (np.isfinite(imit_p) and 0.0 <= imit_p <= 1.0) or (imit_p > 0.0 and not genes):
        raise ValueError("imitation needs genes and 0 <= imit_p <= 1")
    if moved and not share:
        raise ValueError("moved needs help paid from the store (share)")
    if not (np.isfinite(cfrac) and 0.0 <= cfrac <= 1.0):
        raise ValueError("cfrac must lie in [0, 1]")
    if not (np.isfinite(rcost) and 0.0 <= rcost <= 1.0):
        raise ValueError("rcost must lie in [0, 1]")
    if rcost > 0.0 and (not genes or not share or moved):
        raise ValueError("rcost needs genes and share, and not moved")
    if rmode not in (0, 1):
        raise ValueError("rmode must be 0 (refusals by standing) or 1 (every meeting with a receiver seen in bad standing)")
    if team is not None:
        tn_, th_, ta_, tV_, tc_, tph_ = (float(v) for v in team)
        if not (genes and share and not moved and rcost == 0.0 and int(tn_) == tn_ and 2 <= tn_ <= 9 and th_ > 0.0
                and ta_ > 0.0 and tV_ >= 0.0 and tc_ >= 0.0 and 0.0 < tph_ <= 1.0
                and all(np.isfinite([th_, ta_, tV_, tc_, tph_]))):
            raise ValueError("team needs genes and share, not moved, rcost 0, 2 <= tn <= 9, th, ta > 0, tV, tc >= 0, "
                             "0 < tph <= 1")
    if arm == NOCHOICE and team is None:
        raise ValueError("arm NOCHOICE needs team hunting")
    if not (np.isfinite(pdisp) and 0.0 <= pdisp <= 1.0):
        raise ValueError("pdisp must lie in [0, 1]")
    if not (np.isfinite(pswap) and 0.0 <= pswap <= 1.0):
        raise ValueError("pswap must lie in [0, 1]")
    if swapmatch and not genes:
        raise ValueError("swapmatch needs genes")
    if imit_neutral and not imit_p > 0.0:
        raise ValueError("imit_neutral needs imit_p > 0")
    if imit_sig not in ("post", "pre", "income"):
        raise ValueError("imit_sig must be 'post', 'pre' or 'income'")
    if imit_sig != "post" and (not imit_p > 0.0 or imit_neutral):
        raise ValueError("imit_sig other than 'post' needs imit_p > 0 and rung 17b's energy rule (not imit_neutral)")
    swst = np.zeros(1) if swstat is None else swstat                # diagnostic counters, filled in place (len 7)
    if swstat is not None and not (isinstance(swstat, np.ndarray) and swstat.dtype == np.float64
                                   and swstat.shape == (7,)):
        raise ValueError("swstat must be a float64 array of length 7")
    tpar = np.array(team, np.float64) if team is not None else np.zeros(6)
    thist = np.zeros((gens, NTM))
    imhist = np.zeros((gens, 2), np.int64)
    mvhist = np.zeros((gens, NMV))
    mu_lab = 0.0 if genes else float(mu)                # rung 17a: labels are founder lineages, never mutated
    cap = int(n)
    if reseed:
        _seed(seed)
    stats, stats_g1 = np.zeros(NST), np.zeros(NST)
    counts = np.zeros((gens + 1, 3), np.int64)
    audit = np.zeros((gens, 13), np.int64)
    if init is None:
        na, nc = int(round(xa * cap)), int(round(xc * cap))
        nn = cap
        pos = _perm(cap)                          # first draws of the run: cells of the starting individuals
        grid = -np.ones(cap, np.int64)
        grid[pos] = np.arange(nn)
        VT = np.ones((nn, nn), np.uint8)
        Ecar = np.zeros(nn)
    else:
        na, nc, VT, Ecar, pos, grid, stock0, G0, B0 = init
        na, nc = int(na), int(nc)
        VT, Ecar = np.array(VT, np.uint8), np.array(Ecar, np.float64)
        pos, grid = np.array(pos, np.int64), np.array(grid, np.int64)
        nn = VT.shape[0]
        check_init(na, nc, VT, Ecar, pos, grid, stock0, G0, B0, cap)
    counts[0] = na, nc, nn
    esum = np.zeros(3)
    bhist = np.zeros((gens, 3, 6), np.int64)
    fhist = np.zeros((gens, 3, 3), np.int64)
    fdhist = np.zeros((gens, 3), np.int64)
    svhist = np.zeros((gens, 4), np.int64)
    fshist = np.zeros((gens, NFS), np.int64)
    sphist = np.zeros((gens, NSP), np.int64)
    asshist = np.full((gens // ASS_EVERY, NAS), np.nan)
    obshist = np.zeros((gens, 2), np.int64)
    fohist = np.zeros((gens, 3), np.int64)
    unhist = np.zeros((gens, 2), np.int64)
    fghist = np.zeros((gens, 1), np.int64)
    stock = np.zeros(cap, np.int64)
    genestate = np.full((gens + 1, NGS), np.nan)
    ghist = np.zeros((gens, NGH), np.int64)
    G = np.zeros(nn)
    Bg = np.zeros(nn)
    G[na:] = 1.0                                       # ALLC (1, 1), DISC (1, 0), ALLD (0, 0)
    Bg[na:na + nc] = 1.0
    if init is not None:                               # level 2: genes and food stock from the saved state
        G, Bg = np.array(G0, np.float64), np.array(B0, np.float64)
        stock = np.array(stock0, np.int64)
    if markers:
        if not genes:
            raise ValueError("markers need genes (labels then only mark founder lineages)")
        G[na:na + nc] = 0.0                            # marker lineage: defectors under the ALLC label
        Bg[na:na + nc] = 0.0
    if disc_defect:
        if not markers:
            raise ValueError("disc_defect is the markers calibration")
        G[na + nc:] = 0.0                              # calibration: DISC-labelled defectors
    if genes:
        gene_stats(G, Bg, genestate[0])
    debt = np.zeros(nn)                                # rung 17h: debts start at 0 in every run_sp call
    extinct_at = -1
    g_last = -1
    for g in range(gens):
        if extinct_at < 0:
            first = g == 0 and init is None            # a continued state has no first generation
            st = stats_g1 if first else stats
            Erep = np.zeros(nn)
            births = np.zeros(nn, np.int64)
            cost = (np.zeros(nn), np.zeros(nn, np.int64), np.zeros(nn, np.int64), fhist[g], np.zeros(nn, np.int64),
                    int(food), fdhist[g], np.zeros(nn, np.bool_), float(theta), svhist[g], fshist[g])
            new_na, new_nc, new_n = generation_sp(na, nc, cap, k, b, c, q, o, e, a, s, mu_lab, arm, st, audit[g],
                                                  VT, first, float(pe), first, float(lam), Ecar, Erep, esum,
                                                  births, bhist[g], float(kappa), cost, pos, grid, W, H, sphist[g],
                                                  int(ro), obshist[g], int(fcap), stock, fohist[g],
                                                  bool(share), unhist[g], float(pdeath), int(catch), bool(genes),
                                                  G, Bg, ghist[g], bool(moved), mvhist[g],
                                                  float(cfrac), float(rcost), debt, int(rmode),
                                                  team is not None, tpar, thist[g])
            g_last = g
            if genes and (audit[g, 3:9] != 0).any():
                raise ValueError("label mutation check failed (labels are founder lineages)")
            if new_n < 3:
                extinct_at = g + 1
                na, nc, nn = 0, 0, 0
                G, Bg = np.zeros(0), np.zeros(0)
                lost_ = float(debt.sum())
                mvhist[g, 7] += lost_
                mvhist[g, 1] += lost_
                debt = np.zeros(0)
            else:
                sc_, sd_, sa_ = audit[g, 10], audit[g, 11], audit[g, 12]
                S_ = sc_ + sd_ + sa_
                VT_new = np.ones((new_n, new_n), np.uint8)
                Ecar_new = np.zeros(new_n)
                s_old = np.empty(S_, np.int64)
                s_new = np.empty(S_, np.int64)
                if remap_sp(VT, VT_new, na, nc, new_na, new_nc, sa_, sc_, sd_, stats, cost[0], Ecar_new,
                            cost[7], s_old, s_new) > 0:
                    raise ValueError("survivor-memory check failed")
                debt_new = np.zeros(new_n)                     # rung 17h: survivors keep their debt, newborns owe 0
                kept_ = 0.0
                for u in range(S_):
                    debt_new[s_new[u]] = debt[s_old[u]]
                    kept_ += debt[s_old[u]]
                lost_ = float(debt.sum()) - kept_
                if lost_ < -1e-9:
                    raise ValueError("debt remap check failed")
                mvhist[g, 7] += max(lost_, 0.0)
                mvhist[g, 1] += max(lost_, 0.0)
                debt = debt_new
                stock_before = stock.copy()
                Gn = np.zeros(new_n)
                Bn = np.zeros(new_n)
                pos, grid, _, _ = spatial_step(pos, na, nc, births, audit[g, 3:9].copy(), new_na, new_nc, s_old,
                                               s_new, W, H, sphist[g],
                                               bool(forage), stock, fghist[g], bool(genes), G, Bg, Gn, Bn,
                                               float(mu), float(sigma), ghist[g], bool(rand_place),
                                               float(pdisp), float(pswap), bool(swapmatch), swst)
                if genes:
                    G, Bg = Gn, Bn
                    Esig = Ecar_new
                    if imit_sig != "post":             # set "pre": survivors compare the store before births or income
                        Esig = np.zeros(new_n)
                        for u in range(S_):
                            if abs(Erep[s_old[u]] - Ecar_new[s_new[u]] - kappa * cost[2][s_old[u]]) > 1e-9:
                                raise ValueError("imit_sig signal check failed")
                            Esig[s_new[u]] = Erep[s_old[u]] - (lam * Ecar[s_old[u]] if imit_sig == "income" else 0.0)
                    if imit_p > 0.0 and imitate(G, Bg, Esig, pos, grid, W, H, float(imit_p), float(kappa),
                                                imhist[g], bool(imit_neutral)) > 0:
                        raise ValueError("imitation check failed")
                    gene_stats(G, Bg, genestate[g + 1])
                if check_stock_kept(stock_before, stock) > 0:
                    raise ValueError("stock check failed (stock changed during the transition)")
                VT, Ecar = VT_new, Ecar_new
                na, nc, nn = new_na, new_nc, new_n
            fshist[g, 9] = cap - nn
            if (g + 1) % ASS_EVERY == 0 and nn > 0:
                assortment(pos, grid, na, W, H, asshist[(g + 1) // ASS_EVERY - 1])
        counts[g + 1] = na, nc, nn
        if heartbeat is not None and ((g + 1) % every == 0 or g + 1 == gens):
            heartbeat(g + 1)
    if g_last >= 0 and debt.shape[0] > 0:            # rung 17h: what is still owed is written off
        wo_ = float(debt.sum())
        mvhist[g_last, 8] += wo_
        mvhist[g_last, 1] += wo_
    out = (counts, audit, stats, stats_g1, esum, bhist, fhist, fdhist, svhist, fshist, extinct_at, sphist, asshist,
           obshist, fohist, unhist, fghist)
    if return_state:
        return out + (VT, Ecar, pos, grid, stock) + (genestate, ghist, G, Bg, imhist, mvhist, thist)
    return out + (genestate, ghist, G, Bg, imhist, mvhist, thist)


def check_init(na, nc, VT, Ecar, pos, grid, stock, G, Bg, cap):
    """A saved state must be one run_sp could hold between transitions; raises ValueError otherwise."""
    nn = VT.shape[0]
    if VT.ndim != 2 or VT.shape != (nn, nn) or nn < 3 or nn > cap:
        raise ValueError("init: views must be square with 3 <= n <= capacity")
    if not (0 <= na and 0 <= nc and na + nc <= nn):
        raise ValueError("init: label blocks")
    for arr in (Ecar, pos, G, Bg):
        if np.asarray(arr).shape != (nn,):
            raise ValueError("init: per-individual arrays must have length n")
    if np.asarray(grid).shape != (cap,) or np.asarray(stock).shape != (cap,):
        raise ValueError("init: grid and stock must have one entry per cell")
    if len(np.unique(pos)) != nn or pos.min() < 0 or pos.max() >= cap:
        raise ValueError("init: cells must be distinct and on the grid")
    g2 = -np.ones(cap, np.int64)
    g2[pos] = np.arange(nn)
    if not np.array_equal(g2, grid):
        raise ValueError("init: grid does not match the cells")
    G, Bg, Ecar = np.asarray(G, float), np.asarray(Bg, float), np.asarray(Ecar, float)
    if not (np.isfinite(G).all() and np.isfinite(Bg).all() and (G >= 0).all() and (G <= 1).all()
            and (Bg >= 0).all() and (Bg <= 1).all()):
        raise ValueError("init: genes must lie in [0, 1]")
    if not np.isfinite(Ecar).all() or (Ecar < 0).any() or (np.asarray(stock) < 0).any():
        raise ValueError("init: energy and stock must be finite and non-negative")
    if not set(np.unique(VT).tolist()).issubset({0, 1}):
        raise ValueError("init: views must be 0 or 1")


@njit(cache=True)
def _perm(m):
    """Uniform permutation by the same Fisher-Yates as play's order shuffle."""
    p = np.arange(m)
    for x in range(m - 1, 0, -1):
        y = np.random.randint(0, x + 1)
        tmp = p[x]
        p[x] = p[y]
        p[y] = tmp
    return p
