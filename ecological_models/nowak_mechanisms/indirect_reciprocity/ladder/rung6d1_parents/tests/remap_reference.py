"""Independent plain-Python reference for rung 6b's survivor remap, given the chosen survivors (no model code).
VT[t][w] = w's view of t. Old blocks ALLD [0, na), ALLC [na, na + nc), DISC rest; new blocks the same with the new
counts; within each new block, survivors first in the given order."""


def remap_reference(VT, old_na, old_nc, new_na, new_nc, chosen):
    """chosen = (ALLD survivors, ALLC survivors, DISC survivors) as lists of old indices in drawn order."""
    n = len(VT)
    new_lo = [0, new_na, new_na + new_nc]
    old_to_new = {}
    for blk, lst in enumerate(chosen):
        for u, t in enumerate(lst):
            old_to_new[t] = new_lo[blk] + u
    new = [[1 if t != w else 0 for w in range(n)] for t in range(n)]
    for t_old, t_new in old_to_new.items():
        for w_old, w_new in old_to_new.items():
            if t_old != w_old:
                new[t_new][w_new] = VT[t_old][w_old]
    return new
