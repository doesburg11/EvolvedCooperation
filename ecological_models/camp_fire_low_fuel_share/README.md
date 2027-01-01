# Camp fire: from which share do low-fuel predators grow among helpers?

**Status (2027-01-01): GROWS AT THE HIGHER TESTED SHARES (35% and 50%), closed.** At 2% to 20% low fuel changed little (it
shrank at 5% and 10%). When nobody could move it grew at every share; with newborns near their mother it shrank at every
share. So in this set-up moves to warmer camps hold low fuel back, enough to stop it at the small shares and not at the two
largest. Why is not shown, and following is set by hand. Forecast 35%. No framework level; hard stop.
Results: [RESULTS.md](RESULTS.md).

Where newborns start in a random camp, helping in the camp fire model keeps falling and coming back, and the record of
descent in [`../camp_fire_fall_trace`](../camp_fire_fall_trace/README.md) found no excess of descendants for low-fuel
newborns of helpers while low fuel was rare. Here the share of low-fuel predators is set by hand (2% to 50%) in a settled
world of helpers, without mutation, and its growth over 2,000 steps is measured. Beside it: newborns near their mother,
nobody able to move, and two checks of the method (a random fire, and a switched kind that differs by a label only).

- [PREREG.md](PREREG.md): the design, the outcomes, the forecast.
- `world.py`: the world; `run_share.py`: the stages; `run_all.sh`: tests, run and verdict.
