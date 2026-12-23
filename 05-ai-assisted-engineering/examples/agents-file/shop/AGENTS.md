# AGENTS.md

Coupon rules for the checkout. Plain Python, no dependencies.

## Commands

- Test: `python -m unittest discover tests`. Run it before you say that you are done, and paste the last lines.

## Rules

- Money is `Decimal`, never `float`. Round only in `coupons.py`, with `ROUND_HALF_UP`.
- A refused coupon raises `ValueError`. The checkout shows its text to the customer, so it has no internal details.
- Test both sides of every limit: the last day and the next one, the minimum and one cent less.
- Ask before you add a dependency, or change the arguments of `apply_coupon`. Two other services call it.

## Never

- Change or remove an existing test to make it pass. If a test is wrong, say why and stop.
