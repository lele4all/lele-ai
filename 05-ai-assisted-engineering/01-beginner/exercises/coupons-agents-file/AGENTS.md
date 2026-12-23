# AGENTS.md

`coupons.py` is the example. `weak_tests.py` is bad on purpose, for a lesson: do not improve it.

## Commands

- Test, in this folder: `python -m unittest weak_tests strong_tests`
- After a change of `coupons.py`: `python ../mutate.py coupons.py strong_tests.py`

## Rules

- The lessons show the output of these commands. If a change makes it different, update the lessons too.
- Money is `Decimal`, never `float`.
