# Exercises — 02 Intermediate

Try each one before you open the solution. The commands run in `05-ai-assisted-engineering/examples`.

## Exercise 1 — Review real code of a model

[`model-attempt/coupons.py`](model-attempt/coupons.py) is attempt 1 of the [task with rules](../../examples/tasks/rules.txt), exactly as the local model
wrote it. It passed 6 of 7 checks.

1. Find the defect by reading. Do not run anything yet.
2. Find something that nobody asked for.
3. Which test shows the defect? Which one of `weak_tests.py` would have found it?

<details>
<summary>Solution</summary>

**1.** The variable of the coupon gets the wrong date:

```python
last_day = today  # Assuming the day of checkout is checked against last_day

if last_day > last_day:
```

A date is never later than itself, so no coupon expires. The name is right, the error message is right, and the docstring says "The order must be on or
before last_day". Only the code is wrong. The comment has the word "Assuming". Search for it, and for "for now" and "simplified", in every change.

**2.** `if percent <= 0: raise ValueError(...)`. The task has no such rule. It may be a good idea, but it is a decision, so it belongs in the description.

**3.** Any test with a day after the last one, so `test_expired_coupon` finds it, even with a date one year later. A weak test is still better than none.

```bash
python acceptance.py < ../02-intermediate/exercises/model-attempt/coupons.py | python -m json.tool
```

```text
{
    "a valid coupon": null,
    "no coupon": null,
    "valid on the last day": null,
    "refused after the last day": "expected a ValueError, got Decimal('45.00')",
    "a total equal to the minimum": null,
    "refused below the minimum": null,
    "half a cent is rounded up": null
}
```

You read this file before you ran it, so the container is not necessary here.

</details>

## Exercise 2 — Write the change that was asked for

Take [`review/before/`](../../examples/review/before) and the [request](../../examples/review/request.md).

1. Write the new tests first, from the request only. Keep the old ones. How many fail against `review/after/shipping.py`?
2. Write the code, by hand or with an agent.
3. Use `mutate.py`. Is a change left that no test notices?

<details>
<summary>Solution</summary>

[The tests](shipping/test_shipping.py) and [the code](shipping/shipping.py). Two tests are new: one for both sides of the limit, and one for express.

```bash
cd review/after
python < ../../../02-intermediate/exercises/shipping/test_shipping.py 2>&1 | grep -E "^(FAIL|Ran)"
```

```text
FAIL: test_express_keeps_its_price (__main__.Shipping.test_express_keeps_its_price)
FAIL: test_other_countries_are_refused (__main__.Shipping.test_other_countries_are_refused)
FAIL: test_standard_is_free_from_50 (__main__.Shipping.test_standard_is_free_from_50)
FAIL: test_unknown_methods_are_refused (__main__.Shipping.test_unknown_methods_are_refused)
Ran 5 tests in 0.001s
FAILED (failures=4)
```

Four defects, four tests. And with the right code, from `examples/`:

```bash
python mutate.py ../02-intermediate/exercises/shipping/shipping.py ../02-intermediate/exercises/shipping/test_shipping.py
```

```text
9 of 9 changes were noticed
```

The real change is three lines. Compare it with the diff of the lesson.

</details>
