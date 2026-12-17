"""Individual-based simulation of Gavrilets (2012), "Human origins and the transition from
promiscuity to pair-bonding", PNAS 109(25): 9923-9928, with its Supplementary Information.

One function, `simulate`, covers the paper's pair-bonding model and, with two switches, the
simpler mate-provisioning model used for the engine check (Figure S3).

What the paper specifies and this file follows:

- G groups of N males and N females; diploid; two unlinked additive loci with a continuum of
  alleles: a male-expressed provisioning locus (one value per dominance rank) and a
  female-expressed faithfulness locus.
- Each generation every male draws a strength s uniformly from [(1 - sigma)/2, (1 + sigma)/2];
  his rank in the group follows from s; his provisioning effort p is his genotype's value at
  that rank; his fighting effort is m = 1 - p.
- Pair formation: the probability of a bond between a male with effort p and a female with
  faithfulness f is proportional to psi = exp(omega * f * p)  (Eq. 6).
- Paternity of the bonded male: P = 1 - (1 - f)(1 - gamma p)  (Eq. 4).
- Female fertility: B = (1 + p)^alpha * (1 - eps * P^4)  (Eqs. 2 and 5, C = 1).
- The remaining paternity 1 - P goes to the group's males in proportion to (s m)^beta (Eq. 3);
  the bonded male takes part in that contest too (Table 1, pair-bonding row).
- Expected number of offspring of a female: 2 (1.02 + eps) B, the same number of sons and
  daughters. Sons stay in the native group, daughters disperse at random.
- Mutation: probability mu per gene per generation, effect uniform on [-0.05, 0.05]; a mutation
  of the provisioning gene changes the values at all ranks independently.

What the paper leaves open and this file decides (listed in the README as well):

- A phenotype is the mean of the two alleles; allele values are kept within [0, 1].
- One-to-one pairs are drawn one at a time: among the males and females still unpaired, a pair
  is drawn with probability proportional to psi.
- The number of sons (and of daughters) of a female is floor(x) plus one with probability
  frac(x), x = (1.02 + eps) B.
- Each group keeps N of its sons, drawn at random. A group with fewer than N sons is filled
  with sons drawn at random from the whole population's offspring (counted in the output).
- The G N daughters of the next generation are drawn at random, without replacement, from all
  daughters, and placed in groups at random.
- If no male in a group fights (all m = 0), the remaining paternity is shared equally.
- The starting values of the traits (the paper does not state them).

Two of these choices can be changed (PREREG2.md, 2026-12-17). Adding the two alleles instead of
averaging them is the same model with twice the mutation width (`mut_w`), because alleles between
0 and 0.5 that are added equal alleles between 0 and 1 that are averaged. `group_competition=True`
gives productive groups more places for their sons (see `_source_groups`).
"""

import numpy as np
from numba import njit


@njit(cache=True)
def _clip01(x):
    if x < 0.0:
        return 0.0
    if x > 1.0:
        return 1.0
    return x


@njit(cache=True)
def _make_child(g, j, child_p, child_f, fem_p, fem_f, male_p, male_f, mate, pat, cum_w, N,
                mu, mut_w, rank_dependent, f_evolves):
    """Fill child_p[2, N] and child_f[2] for a child of female j of group g."""
    # Father: the bonded male with probability P, otherwise a draw from the contest.
    if np.random.random() < pat[g, j]:
        father = mate[g, j]
    else:
        total = cum_w[g, N - 1]
        if total <= 0.0:
            father = np.random.randint(N)
        else:
            u = np.random.random() * total
            father = N - 1
            for k in range(N):
                if u < cum_w[g, k]:
                    father = k
                    break
    # Two unlinked loci: an independent pick of one allele per locus from each parent.
    a = np.random.randint(2)
    b = np.random.randint(2)
    for r in range(N):
        child_p[0, r] = fem_p[g, j, a, r]
        child_p[1, r] = male_p[g, father, b, r]
    child_f[0] = fem_f[g, j, np.random.randint(2)]
    child_f[1] = male_f[g, father, np.random.randint(2)]
    # Mutation, per gene copy.
    for c in range(2):
        if np.random.random() < mu:
            if rank_dependent:
                for r in range(N):
                    child_p[c, r] = _clip01(child_p[c, r] + (2.0 * np.random.random() - 1.0) * mut_w)
            else:
                v = _clip01(child_p[c, 0] + (2.0 * np.random.random() - 1.0) * mut_w)
                for r in range(N):
                    child_p[c, r] = v
        if f_evolves and np.random.random() < mu:
            child_f[c] = _clip01(child_f[c] + (2.0 * np.random.random() - 1.0) * mut_w)


@njit(cache=True)
def _draw_pairs(p, f, omega, N, psi, free_m, free_f, mate_row):
    """One-to-one pairs, drawn one at a time among those still unpaired, with probability
    proportional to exp(omega f p). Writes the male of each female into mate_row."""
    for a in range(N):
        free_m[a] = a
        free_f[a] = a
        for b in range(N):
            psi[a, b] = np.exp(omega * f[b] * p[a])   # male a, female b
    n_free = N
    while n_free > 0:
        total = 0.0
        for a in range(n_free):
            for b in range(n_free):
                total += psi[free_m[a], free_f[b]]
        u = np.random.random() * total
        pick_a = n_free - 1
        pick_b = n_free - 1
        acc = 0.0
        found = False
        for a in range(n_free):
            for b in range(n_free):
                acc += psi[free_m[a], free_f[b]]
                if u < acc:
                    pick_a = a
                    pick_b = b
                    found = True
                    break
            if found:
                break
        mate_row[free_f[pick_b]] = free_m[pick_a]
        free_m[pick_a] = free_m[n_free - 1]
        free_f[pick_b] = free_f[n_free - 1]
        n_free -= 1


@njit(cache=True)
def _source_groups(n_sons_g, u, source):
    """For each of the G places, the group whose sons fill it, in proportion to the groups' numbers
    of sons. Evenly spaced points with one random shift u in [0, 1): a group with x times the
    average number of sons gets floor(x) or ceil(x) places, x on average. Writes into source."""
    G = len(n_sons_g)
    total = n_sons_g.sum()
    h = 0
    acc = n_sons_g[0]
    for k in range(G):
        point = (k + u) * total / G
        while point >= acc and h < G - 1:
            h += 1
            acc += n_sons_g[h]
        source[k] = h


@njit(cache=True)
def simulate(seed, G, N, alpha, beta, gamma, sigma, omega, eps, mu, mut_w, generations,
             record_every, rank_dependent, f_evolves, p_init, f_init, group_competition=False):
    """Run the model and return recorded means and the final genotypes.

    Rank index 0 is the weakest male of a group, N - 1 the strongest.

    group_competition : False, as registered first: each group keeps N of its own sons. True: the
    G places for groups of sons go to the old groups in proportion to their numbers of sons; the
    N sons in a place still come from one group. So a productive group can split into two and an
    unproductive one can disappear; a group with two places draws N sons for each from all its sons.

    Returns
    -------
    rec_t : generations at which a record was taken (before reproduction of that generation)
    rec_p_rank : mean provisioning effort of the males at each rank, shape (records, N)
    rec_f : mean female faithfulness
    rec_B : mean female fertility B
    rec_P : mean paternity of the bonded male
    filled : (sons filled in from outside their group, daughters drawn with replacement), totals
    male_p, fem_f : final genotypes, shapes (G, N, 2, N) and (G, N, 2)
    """
    np.random.seed(seed)
    growth = 1.02 + eps

    male_p = np.full((G, N, 2, N), p_init)
    fem_p = np.full((G, N, 2, N), p_init)
    male_f = np.full((G, N, 2), f_init)
    fem_f = np.full((G, N, 2), f_init)
    new_male_p = np.empty_like(male_p)
    new_fem_p = np.empty_like(fem_p)
    new_male_f = np.empty_like(male_f)
    new_fem_f = np.empty_like(fem_f)

    n_rec = generations // record_every + 1
    rec_t = np.zeros(n_rec, dtype=np.int64)
    rec_p_rank = np.zeros((n_rec, N))
    rec_f = np.zeros(n_rec)
    rec_B = np.zeros(n_rec)
    rec_P = np.zeros(n_rec)
    filled = np.zeros(2, dtype=np.int64)

    mate = np.zeros((G, N), dtype=np.int64)     # bonded male of each female
    pat = np.zeros((G, N))                      # paternity P of the bonded male
    cum_w = np.zeros((G, N))                    # cumulative contest weights of the males
    n_kids = np.zeros((G, N), dtype=np.int64)   # sons (= daughters) of each female

    s = np.zeros(N)
    p = np.zeros(N)
    f = np.zeros(N)
    rank = np.zeros(N, dtype=np.int64)
    free_m = np.zeros(N, dtype=np.int64)
    free_f = np.zeros(N, dtype=np.int64)
    psi = np.zeros((N, N))
    child_p = np.zeros((2, N))
    child_f = np.zeros(2)
    max_kids = int(np.ceil(growth * (2.0 ** alpha))) + 1
    pool_g = np.zeros(G * N * max_kids, dtype=np.int64)
    pool_j = np.zeros(G * N * max_kids, dtype=np.int64)
    sons = np.zeros(N * max_kids, dtype=np.int64)
    n_sons_g = np.zeros(G, dtype=np.int64)
    source = np.arange(G)                       # group whose sons fill each place

    rec = 0
    for t in range(generations + 1):
        record = (t % record_every == 0)
        sum_p_rank = np.zeros(N)
        sum_f = 0.0
        sum_B = 0.0
        sum_P = 0.0

        # ---- Within each group: strengths, ranks, pairs, paternity, fertility.
        for g in range(G):
            for i in range(N):
                s[i] = 0.5 - 0.5 * sigma + sigma * np.random.random()
            order = np.argsort(s)
            for r in range(N):
                rank[order[r]] = r
            for i in range(N):
                r = rank[i] if rank_dependent else 0
                p[i] = 0.5 * (male_p[g, i, 0, r] + male_p[g, i, 1, r])
                f[i] = 0.5 * (fem_f[g, i, 0] + fem_f[g, i, 1])

            _draw_pairs(p, f, omega, N, psi, free_m, free_f, mate[g])

            acc = 0.0
            for k in range(N):
                acc += (s[k] * (1.0 - p[k])) ** beta
                cum_w[g, k] = acc

            for j in range(N):
                i = mate[g, j]
                P = 1.0 - (1.0 - f[j]) * (1.0 - gamma * p[i])
                B = (1.0 + p[i]) ** alpha * (1.0 - eps * P ** 4)
                pat[g, j] = P
                x = growth * B
                n = int(np.floor(x))
                if np.random.random() < x - n:
                    n += 1
                n_kids[g, j] = n
                if record:
                    sum_f += f[j]
                    sum_B += B
                    sum_P += P
            if record:
                for i in range(N):
                    sum_p_rank[rank[i]] += p[i]

        if record:
            for r in range(N):
                rec_p_rank[rec, r] = sum_p_rank[r] / G
            rec_t[rec] = t
            rec_f[rec] = sum_f / (G * N)
            rec_B[rec] = sum_B / (G * N)
            rec_P[rec] = sum_P / (G * N)
            rec += 1
        if t == generations:
            break

        # ---- Offspring pool: one entry per son (and one per daughter) of every female.
        n_pool = 0
        for g in range(G):
            n_before = n_pool
            for j in range(N):
                for _ in range(n_kids[g, j]):
                    pool_g[n_pool] = g
                    pool_j[n_pool] = j
                    n_pool += 1
            n_sons_g[g] = n_pool - n_before
        if group_competition:
            _source_groups(n_sons_g, np.random.random(), source)

        # ---- Sons stay: each group keeps N of its own sons, drawn at random.
        for g in range(G):
            own = source[g]                     # g itself without group competition
            n_sons = 0
            for j in range(N):
                for _ in range(n_kids[own, j]):
                    sons[n_sons] = j
                    n_sons += 1
            for i in range(N):
                if i < n_sons:
                    k = i + np.random.randint(n_sons - i)
                    tmp = sons[i]
                    sons[i] = sons[k]
                    sons[k] = tmp
                    gg = own
                    jj = sons[i]
                else:
                    k = np.random.randint(n_pool)
                    gg = pool_g[k]
                    jj = pool_j[k]
                    filled[0] += 1
                _make_child(gg, jj, child_p, child_f, fem_p, fem_f, male_p, male_f, mate, pat,
                            cum_w, N, mu, mut_w, rank_dependent, f_evolves)
                for c in range(2):
                    for r in range(N):
                        new_male_p[g, i, c, r] = child_p[c, r]
                    new_male_f[g, i, c] = child_f[c]

        # ---- Daughters disperse: G N drawn at random from all daughters, placed at random.
        for d in range(G * N):
            if d < n_pool:
                k = d + np.random.randint(n_pool - d)
                tg = pool_g[d]
                pool_g[d] = pool_g[k]
                pool_g[k] = tg
                tj = pool_j[d]
                pool_j[d] = pool_j[k]
                pool_j[k] = tj
                gg = pool_g[d]
                jj = pool_j[d]
            else:
                k = np.random.randint(n_pool)
                gg = pool_g[k]
                jj = pool_j[k]
                filled[1] += 1
            _make_child(gg, jj, child_p, child_f, fem_p, fem_f, male_p, male_f, mate, pat,
                        cum_w, N, mu, mut_w, rank_dependent, f_evolves)
            g2 = d // N
            i2 = d % N
            for c in range(2):
                for r in range(N):
                    new_fem_p[g2, i2, c, r] = child_p[c, r]
                new_fem_f[g2, i2, c] = child_f[c]

        male_p, new_male_p = new_male_p, male_p
        fem_p, new_fem_p = new_fem_p, fem_p
        male_f, new_male_f = new_male_f, male_f
        fem_f, new_fem_f = new_fem_f, fem_f

    return rec_t, rec_p_rank, rec_f, rec_B, rec_P, filled, male_p, fem_f
