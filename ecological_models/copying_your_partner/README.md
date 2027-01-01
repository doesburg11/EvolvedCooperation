# Copying the partner you interact with (Cohen et al. 2021, rebuilt)

**Status (2027-01-02): replicated, all five registered checks passed.** No goal level: a replication that starts with half cooperators.

**Paper.** Cohen, Lewin-Epstein, Feldman & Ram (2021), *Non-vertical cultural transmission, assortment and the evolution of cooperation*, Proc. R. Soc. B 288:20203162
([open](https://pmc.ncbi.nlm.nih.gov/articles/PMC8150029)).

**The idea.** Helping costs the helper c and gives the partner b. Individuals also copy behaviour from each other. If you tend to copy the same one you just interacted with, whoever is helped often becomes a helper too, and the
benefit of helping lands on helpers. With equal copying rates T, helping spreads if c < b · αT / (1 − T), where α is the chance that you copy your partner and not somebody else. At α = 0 the benefit does not help at all.

**Result.**

- The equations, the thresholds, the three lattice maps and the lasting mixture all come out as in the paper. In the maps the cost at which cooperation gives way differs by less than 0.006.
- Confirmed too: where helpers and defectors live side by side, individuals who copy their partner *less* do better, and helping declines.
- One small gap found: the paper's summary of who wins leaves out one case, which the authors' notebook does name.

Details: [`RESULTS.md`](RESULTS.md). Registration: [`PREREG.md`](PREREG.md).

**Code.** Written from the paper's equations; the order of events on the lattice follows the authors' script
([yoavram-lab/CulturalCooperation](https://github.com/yoavram-lab/CulturalCooperation), CC BY-SA 4.0), which is not copied here.
`model.py` (equations, thresholds, lattice), `run.py` (registered checks and verdict), `compare_with_authors.py` (needs their script), `tests/`, `data/`.

```bash
.conda/bin/python -m ecological_models.copying_your_partner.run equations
.conda/bin/python -m ecological_models.copying_your_partner.run lattice
.conda/bin/python -m ecological_models.copying_your_partner.run verdict
```

**Follow-up:** [`evolving_willingness_to_copy`](../evolving_willingness_to_copy/README.md), where the willingness to copy is inherited and can evolve (level 1, in one setting).
