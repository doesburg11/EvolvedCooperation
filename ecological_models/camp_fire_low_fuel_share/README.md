# Camp fire: from which share do low-fuel predators grow among helpers?

**Status (2027-01-01): REGISTERED, not yet run.** One attempt, hard stop after it. No framework level.

Where newborns start in a random camp, helping in the camp fire model keeps falling and coming back, and the record of
descent in [`../camp_fire_fall_trace`](../camp_fire_fall_trace/README.md) found no excess of descendants for low-fuel
newborns of helpers while low fuel was rare. Here the share of low-fuel predators is set by hand (2% to 50%) in a settled
world of helpers, without mutation, and its growth over 2,000 steps is measured. Beside it: newborns near their mother,
nobody able to move, and two checks of the method (a random fire, and a switched kind that differs by a label only).

- [PREREG.md](PREREG.md): the design, the outcomes, the forecast.
- `world.py`: the world; `run_share.py`: the stages; `run_all.sh`: tests, run and verdict.
