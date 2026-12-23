# Reference solution — Loyalty points

Try the [challenge](../../challenges/loyalty-points/README.md) first. This is one solution, not the only one.

```bash
cd 05-ai-assisted-engineering/02-intermediate/challenges/loyalty-points
python check.py pull-request/test_points.py
python check.py ../../solutions/loyalty-points/test_review.py
```

The tests of the pull request, and then [the tests of the review](test_review.py):

```text
defects found: 0 of 6
FAIL: read request.md again, one rule at a time.
```

```text
defects found: 6 of 6
PASS
```

## The idea

| # | Defect | It shows with | The request |
| --- | --- | --- | --- |
| 1 | Cents are rounded, so 30.99 EUR gives 31 points | `earn(Decimal("30.99"), "basic")` | "each **full** euro" |
| 2 | Every level that is not `basic` gets double points, also a typing error | `earn(Decimal("30.00"), "platinum")` | "Anything else is an error" |
| 3 | Negative points are accepted: the order gets more expensive, and the balance grows | `redeem(500, -100, Decimal("30.00"))` | "at least 100" |
| 4 | An order can cost less than nothing | `redeem(500, 400, Decimal("3.00"))` | "worth more than the order" |
| 5 | The last day is refused | `is_valid(date(2027, 1, 1), date(2028, 1, 1))` | "up to and including day 365" |
| 6 | The email of the customer is in the log | `log_line({"id": 7, "email": "ana@example.com"}, 50)` | "No personal data" |

[`points.py`](points.py) is the right version. The differences are a few lines, and [`one-defect-each/`](one-defect-each) has them one at a time.

**The most expensive** is 4. The total is negative, and the next system may pay that amount out. **The legal problem** is 6. Logs are copied to other systems
and kept for a long time, and the description even presents it as an advantage.

**Not true in the description:** "validates the input" (2, 3, and 4), "after 365 days" (5), and "all requirements are covered by tests".

## What breaking the code shows

```bash
cd ../../../examples
python mutate.py ../02-intermediate/challenges/loyalty-points/pull-request/points.py ../02-intermediate/challenges/loyalty-points/pull-request/test_points.py
```

```text
12 of 17 changes were noticed
  not noticed, line 6: 365  ->  366
  not noticed, line 19: points > balance  ->  points >= balance
  not noticed, line 27: (today - earned_on).days < VALID_DAYS  ->  (today - earned_on).days <= VALID_DAYS
  not noticed, line 11: Decimal('1')  ->  Decimal('10')
  not noticed, line 11: ROUND_HALF_UP  ->  'ROUND_DOWN'
```

The lines about `VALID_DAYS` and about rounding point to the defects 5 and 1. The others do not appear. 2, 3, and 4 are checks that are **missing**, and there is
nothing to break. For 6, the test looks only for `50 points` in the line.

## The limits of this solution

`mutate.py` also finds holes in the tests of the review:

```bash
python mutate.py ../02-intermediate/solutions/loyalty-points/points.py ../02-intermediate/solutions/loyalty-points/test_review.py
```

```text
17 of 20 changes were noticed
  not noticed, line 21: remove 'if points > balance:'
  not noticed, line 21: points > balance  ->  points >= balance
  not noticed, line 19: 0  ->  1
```

They test the six defects, and not everything. The check of the balance is tested in the file of the pull request, so keep both files. A complete test
would also use the exact balance: `redeem(300, 300, ...)`.

And `check.py` knows six defects. It cannot tell you that there is no seventh.

## Interview talking points

- I wrote the tests from the request before I read the code, so the code could not convince me.
- Each comment has a call and a wrong result. Nobody had to discuss my opinion.
- Six green tests found zero of six defects, because the same author wrote both.
