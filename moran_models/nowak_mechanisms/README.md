# Nowak Mechanisms

This directory contains five named Moran-process packages, one for each of the
five mechanisms for the evolution of cooperation identified in Nowak (2006).
Each package is a thin wrapper over the shared
`moran_models.interaction_kernel.core` engine.

**Status against the ecological goal (2026-12-08):** the packages here are abstract, fixed-population models.
Kin selection, indirect reciprocity and direct reciprocity were each taken step by step from these models towards a
predator-prey-grass ecology (PredPreyGrass). **None of the three has been established there.** See "Status against
the goal" in `ecological_models/nowak_mechanisms/README.md`.

## Shared Engine

All five mechanisms run on the same Moran update loop:

1. Each site produces `B_plus = B_plus_scale * h` from its cooperation trait `h`.
2. Positive effects are routed to neighbors through a mechanism-specific kernel.
3. Each site receives routed benefit `R_plus` and pays private cost `C_scale * h`.
4. Fitness score: `W = base_fitness + R_plus - C`.
5. Local replacement: each site samples a parent from its neighborhood via local
   softmax fitness; trait and lineage are inherited with mutation.

What differs across mechanisms is step 2 — the routing kernel and any
additional per-site state (memory, reputation, group membership) that modulates it.

See `moran_models/interaction_kernel/README.md` for the full engine description.

## Direct Reciprocity Variants

`moran_models/nowak_mechanisms/direct_reciprocity/` contains one pure baseline
and two scaffolded variants:

- `well_mixed/` — same discrete strategies in a well-mixed population, isolating direct reciprocity from network reciprocity.
- `scaffolds/spatial_clustering/` — discrete strategies (`ALLC`, `ALLD`, `TFT`, `GTFT`, `WSLS`) on a spatial grid with repeated PD pair games.
- `scaffolds/continuous_spatial_memory/` — continuous-trait interaction-kernel model with partner memory on a local grid.

## The Five Mechanisms

The five mechanisms do not solve the same phase of the cooperation problem with
equal strength. The useful diagnostic question is: **what creates positive
assortment early enough for cooperation to get started?** Kin selection does it
through relatedness. Network reciprocity does it through spatial or graph
clustering. Group selection does it through variation among groups. Indirect
reciprocity does it through reputation and social information. Direct reciprocity
does it through repeated partner-specific interaction, but only after enough
reciprocal cooperators already meet each other.

A useful distinction is:

- **Emergence**: cooperation starts from rarity in a mostly non-cooperative
  population.
- **Amplification**: an existing cooperative minority grows rather than being
  lost by drift or exploitation.
- **Maintenance**: established cooperation resists invasion by defectors.

In that emergence-specific sense, kin selection is the most fundamental of the
five when the population is genetically assorted: Hamilton's rule can favor
costly helping from the start when relatedness makes enough of the benefit return
to gene copies. Direct reciprocity is different. Repeated interaction and memory
are excellent maintenance conditions, but pure direct reciprocity has a startup
problem when reciprocators are rare and mostly meet defectors first. In practice
it often needs a scaffold such as relatedness, spatial clustering, partner
stability, partner choice, or an initial cooperative frequency above the basin
boundary.

*Qualification (2026-11-19/23):* in this repository's Moran kin-selection runs the helper keeps part of its own
benefit, so the spread from rare is weak altruism, not costly helping (see `kin_selection/README.md`, Caveat). Under the
broad definition in `../../ecological_models/nowak_mechanisms/kin_selection/README.md` (Definition and Goal), that
spread does not count as kin selection; costly help to neighbours spread only in the later ladder step K0
(b/c 12 and 24, local replacement).

*Qualification (2026-11-26):* the public-reputation wrapper should not be read as evidence that its success transfers
to private, noisy information. In a fixed population, from a cooperative start and over 2,000 generations on the
rebased q = 0.8 setting, a registered ladder met its public-record maintenance endpoints through partial observation,
execution and assessment error, unconditional cooperators and mutation (rung 4b: 96/100 test runs, 0/100 shuffled
controls), but its tested private-views rung did not meet the registered bar (45/100 against 80 required; shuffled
control 0/100). The line therefore ends at rung 4b; see
`../../ecological_models/nowak_mechanisms/indirect_reciprocity/ladder/RESULTS.md`.

| Mechanism | Strongest phase | Why |
| --- | --- | --- |
| Kin selection | Emergence and maintenance | Relatedness pre-assorts benefits, so Hamilton's rule can favor helping even from low frequency. |
| Direct reciprocity | Maintenance and amplification | Repeated encounters punish defectors and reward reciprocators, but rare reciprocators are exposed to first-round exploitation. |
| Network reciprocity | Emergence and maintenance | Local graph structure lets cooperative clusters form and shields cluster interiors from defectors. |
| Indirect reciprocity | Amplification and maintenance | Reputation routes future help toward agents with a cooperative record. |
| Group selection | Emergence and maintenance | Between-group competition can favor cooperative groups even when within-group selection favors lower help. |

### Direction of Fundamentality for Emergence

This is not an absolute ranking of biological importance. It is a direction of
fundamentality for **emergence from rarity**: which mechanisms can make
cooperation favored before a cooperative social system is already established.

| Order | Mechanism | Emergence logic | Startup requirement |
| ---: | --- | --- | --- |
| 1 | Kin selection | Costly help can be favored immediately when enough benefit returns to relatives carrying shared genes. | Relatedness or lineage assortment. |
| 2 | Network reciprocity | Cooperators can survive in local clusters because cluster interiors mostly interact with other cooperators. | Spatial or graph clustering; isolated single cooperators still struggle. |
| 3 | Group selection | Cooperative groups can outcompete less cooperative groups even when defectors have an advantage inside each group. | Persistent group boundaries, between-group variation, and group-level copying, extinction, or expansion. |
| 4 | Indirect reciprocity | Reputation makes help flow toward agents with cooperative records, allowing cooperation among non-kin. | Observation, assessment, reputation memory, and enough agreement about who deserves help. |
| 5 | Direct reciprocity | Repeated encounters reward reciprocators and punish defectors after pair histories exist. | Stable partners plus enough initial reciprocal cooperation to cross the basin boundary. |

The relation to kin selection is clearest if all five are read as different
routes to positive assortment:

- **Kin selection**: help relatives because relatives carry copies of the same
  cooperative rule. This is the cleanest genetic emergence mechanism.
- **Network reciprocity**: help neighbors; if cooperators cluster, neighbors are
  disproportionately cooperators. This is assortment by space rather than
  genealogy.
- **Group selection**: help groupmates; groups with more cooperators can leave
  more descendant groups. This is assortment by group boundaries and group-level
  competition.
- **Indirect reciprocity**: help high-reputation agents; reputation directs
  benefit toward agents with cooperative histories. This is assortment by social
  information.
- **Direct reciprocity**: help partners who helped before; partner memory directs
  benefit toward reciprocal partners. This is assortment by repeated dyadic
  history, which is powerful after cooperation has a foothold but weaker as a
  de novo origin mechanism.

Real populations often combine these mechanisms. Kinship can create the first
assortment, spatial clustering can protect it, group competition can amplify it,
and direct or indirect reciprocity can then maintain cooperation among less
related individuals.

### Low-Start Emergence Baseline Check

On 2026-05-08, the non-direct wrappers were tested in isolation with:

```bash
./.conda/bin/python -m moran_models.interaction_kernel.utils.compare_emergence_baselines
```

Stepwise setup:

1. Mechanisms tested: indirect reciprocity, network reciprocity, group
   selection, and kin selection.
2. The initial mean cooperation trait was about `0.119`.
3. The sweep used `B_plus_scale = [0.8, 1.0, 1.2]` and
   `C_scale = [0.10, 0.20, 0.30]`.
4. Each parameter cell used eight seeds and 250 simulation steps.
5. A run counted as emergence success when final mean trait reached at least
   `0.50` and gained at least `0.05` from the low start.

Result summary:

| Mechanism | Full-success cells | Partial-success cells | Mean final trait across cells |
| --- | ---: | ---: | ---: |
| Indirect reciprocity | 9 / 9 | 0 / 9 | 0.969 |
| Kin selection | 2 / 9 | 3 / 9 | 0.431 |
| Network reciprocity | 1 / 9 | 2 / 9 | 0.221 |
| Group selection | 1 / 9 | 2 / 9 | 0.255 |

This is an implementation result, not a universal theoretical ranking. In this
current wrapper, reputation-weighted routing is very strong, so indirect
reciprocity produces cooperation across the whole tested grid. Kin, network,
and group selection also produce cooperation in some isolated baselines, but
their success is more visibly constrained by the cost-benefit setting.

Artifacts:

- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_summary.csv`
- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_replicates.csv`
- `moran_models/interaction_kernel/data/compare_emergence_baselines_20260508_134242_summary.txt`

**Self-routing caveat (2026-11-25, draft pre-registration, no registered run yet).** All four wrappers in this
comparison inherit `include_self_in_neighborhood: True`, so a producer routes part of its own benefit to itself
(1/5 under uniform routing; more for a high-reputation or same-lineage producer). In this table, the sign of
`B/5 − C` matches the sign of the mean trait change in 9/9 cells for network reciprocity and for group selection
(exploratory). [`SELF_ROUTING_DIAGNOSTIC.md`](SELF_ROUTING_DIAGNOSTIC.md) pre-registers a rerun with the producer
removed from its own routing only (`moran_models/interaction_kernel/utils/self_routing_diagnostic.py`).

Stepwise impact:

1. New script `moran_models/interaction_kernel/utils/self_routing_diagnostic.py`: two arms per seed (`self`,
   `noself`); `noself` sets the diagonal of the routing mask to False after model construction, so kernels lose the
   self-route while replacement (`neighbor_indices`) is unchanged. `MODE` in the script selects `"check"` or `"run"`.
2. Stage 0 checks (run 2026-11-25, all passed): routing mask and kernel correct, replacement unchanged, the `self`
   arm reproduces the stored 2026-05-08 replicates exactly, and `B` = `C` = 0 gives identical trajectories.
3. No engine or wrapper code changed.

**Result (2026-11-26, [`RESULTS.md`](RESULTS.md)):** without the self-route, network reciprocity and group selection
spread in none of their cells of interest (0/64 runs; **self-benefit-dependent**), indirect reciprocity still spread
in 8 of 9 cells (**survives**), and kin selection rose a little but reached the criterion in no cell (**mixed**). The
low-start successes of network reciprocity, group selection and kin selection in the table above are therefore weak
altruism; indirect reciprocity's are not.

### Kin Selection

**Website page:** https://humanbehaviorpatterns.org/evolved-cooperation/kin-selection ("Kin Selection: the Moran
Model"). The site's definition of kin selection, the stepwise status table and the ladder in detail are on
https://humanbehaviorpatterns.org/evolved-cooperation/kin-selection-progress ("Kin Selection: Definition and Progress").

Positive benefit is routed with a lineage bias: same-lineage neighbors receive
more weight than other-lineage neighbors. Cooperators that reproduce pass their
lineage label to offspring, so cooperator clusters accumulate same-lineage
neighbors over time, progressively recirculating more benefit back to cooperators.

This operationalises Hamilton's rule $rB > C$ by setting effective relatedness
through `kin_weight_same_lineage` and `kin_weight_other_lineage`.

Key config:

```python
"positive_kernel_mode": "kin_weighted",
"kin_weight_same_lineage": 0.8,
"kin_weight_other_lineage": 0.2,
"C_scale": 0.2,
```

Run: `./.conda/bin/python -m moran_models.nowak_mechanisms.kin_selection.kin_selection_model`

---

### Direct Reciprocity

**Website page:** https://humanbehaviorpatterns.org/evolved-cooperation/direct-reciprocity

The continuous spatial-memory scaffold carries pair-specific memory of which
neighboring sites helped it. Future help is routed preferentially back toward
neighbors that helped before: if site `j` helped site `i`, then `i` is more
likely to route help back to `j` in later steps. After local Moran replacement,
offspring inherit the parent's partner-memory row, so reciprocal local lineages
can persist and spread.

Key config:

```python
"positive_kernel_mode": "uniform",
"direct_reciprocity_mode": "partner_memory",
"direct_reciprocity_cost_mode": "expressed",
"include_self_in_neighborhood": True,
"direct_reciprocity_include_self_interaction": False,
"B_plus_scale": 8.0,
"memory_decay": 0.35,
"memory_baseline_expression": 0.35,
"memory_expression_gain": 0.85,
"C_scale": 0.2,
```

Run: `./.conda/bin/python -m moran_models.nowak_mechanisms.direct_reciprocity.scaffolds.continuous_spatial_memory.continuous_spatial_memory_model`

Spatial-clustering scaffold:

```bash
./.conda/bin/python -m moran_models.nowak_mechanisms.direct_reciprocity.scaffolds.spatial_clustering.spatial_clustering_model
```

Well-mixed variant (pure direct reciprocity):

```bash
./.conda/bin/python -m moran_models.nowak_mechanisms.direct_reciprocity.well_mixed.direct_reciprocity_well_mixed_model
```

---

### Indirect Reciprocity

**Website page:** https://humanbehaviorpatterns.org/evolved-cooperation/indirect-reciprocity

Each site carries a public reputation score. The positive routing kernel is
biased toward higher-reputation recipients so agents with a history of helping
receive more benefit. Reputation updates after each step from observed helping
output, sustaining cooperation through a reputation channel rather than direct
encounter memory.

Key config:

```python
"positive_kernel_mode": "reputation_weighted",
"reputation_default": 0.5,
"reputation_observation_weight": 0.35,
"reputation_kernel_bias": 0.10,
"C_scale": 0.2,
```

Run: `./.conda/bin/python -m moran_models.nowak_mechanisms.indirect_reciprocity.indirect_reciprocity_model`

---

### Network Reciprocity

**Website page:** https://humanbehaviorpatterns.org/evolved-cooperation/network-reciprocity

Positive benefit is routed uniformly over local grid neighbors with no
additional bias. The mechanism relies entirely on spatial structure: the local
neighborhood restricts who receives benefit and who competes for replacement.
Cooperator clusters can maintain higher local average fitness than their
surroundings and expand, without any memory or lineage bias.

Key config:

```python
"positive_kernel_mode": "uniform",
"C_scale": 0.2,
```

Run: `./.conda/bin/python -m moran_models.nowak_mechanisms.network_reciprocity.network_reciprocity_model`

---

### Group Selection

**Website page:** https://humanbehaviorpatterns.org/evolved-cooperation/group-selection

Sites are partitioned into a fixed number of groups. Individual Moran
replacement runs each step. Every `group_selection_interval` steps a
between-group event fires: the highest-mean-fitness group is copied into the
lowest-mean-fitness group. This adds an explicit second level of selection on
top of individual competition.

Key config:

```python
"group_count": 8,
"group_selection_interval": 25,
"group_selection_mode": "copy_best_group_into_worst_group",
"C_scale": 0.2,
```

Run: `./.conda/bin/python -m moran_models.nowak_mechanisms.group_selection.group_selection_model`

---

## Live Viewers

Each mechanism has a pygame live viewer:

```bash
./.conda/bin/python -m moran_models.nowak_mechanisms.kin_selection.kin_selection_pygame_ui
./.conda/bin/python -m moran_models.nowak_mechanisms.direct_reciprocity.scaffolds.continuous_spatial_memory.continuous_spatial_memory_pygame_ui
./.conda/bin/python -m moran_models.nowak_mechanisms.indirect_reciprocity.indirect_reciprocity_pygame_ui
./.conda/bin/python -m moran_models.nowak_mechanisms.network_reciprocity.network_reciprocity_pygame_ui
./.conda/bin/python -m moran_models.nowak_mechanisms.group_selection.group_selection_pygame_ui
```

To launch all five viewers in sequence:

```bash
./.conda/bin/python -m moran_models.interaction_kernel.utils.launch_nowak_live_viewers
```

## Comparison Utilities

Run all five mechanisms under matched parameters and collect summary statistics:

```bash
./.conda/bin/python -m moran_models.interaction_kernel.utils.compare_all_nowak_mechanisms
```

Plot a winner map and delta panels from the latest comparison run:

```bash
./.conda/bin/python -m moran_models.interaction_kernel.utils.plot_nowak_comparison_summary
```

## Beyond These Five

Nowak's taxonomy is a useful compact framework but not an exhaustive list.
Important cooperation mechanisms outside the five include:

- **Partner choice**: agents preferentially interact with cooperative partners and abandon poor ones.
- **Partner control**: agents alter partner incentives through sanctions, punishment, or exclusion.
- **Byproduct mutualism**: an action benefits others because it directly benefits the actor at the same time.
- **Policing**: third parties suppress selfish behavior or stabilize collective rules.
- **Pseudoreciprocity**: an actor benefits another because a more productive partner later improves the actor's own payoff.
- **Greenbeard effects**: a recognizable trait marks cooperators and directs help toward others carrying the same marker.
- **Niche construction and ecological feedback**: cooperative behavior changes the environment, which then feeds back on selection.
- **Institutional enforcement**: norms, monitoring, and punishment stabilize cooperation at social scales.
- **General assortment**: cooperators interact with cooperators more often than random mixing predicts, whether caused by kinship, space, partner choice, tags, ecology, or institutions.

These mechanisms can overlap and combine. The shared condition across all of
them mirrors the repo-level feedback framing: cooperation spreads when enough
of the value it creates returns to cooperators or copies of the cooperative
rule to outweigh the private cost.

## References

- Nowak, M. A. (2006). *Five rules for the evolution of cooperation*. *Science*, 314(5805), 1560–1563. https://doi.org/10.1126/science.1133755
- Hamilton, W. D. (1964). *The genetical evolution of social behaviour. I*. *Journal of Theoretical Biology*, 7(1), 1–16. https://doi.org/10.1016/0022-5193(64)90038-4
- Axelrod, R., & Hamilton, W. D. (1981). *The evolution of cooperation*. *Science*, 211(4489), 1390–1396. https://doi.org/10.1126/science.7466396
- Nowak, M. A., & Sigmund, K. (1998). *Evolution of indirect reciprocity by image scoring*. *Nature*, 393, 573–577. https://doi.org/10.1038/31225
- Ohtsuki, H., Hauert, C., Lieberman, E., & Nowak, M. A. (2006). *A simple rule for the evolution of cooperation on graphs and social networks*. *Nature*, 441, 502–505. https://doi.org/10.1038/nature04605
