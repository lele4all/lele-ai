# Python testing check

A test runs a piece of code and compares the result with the one you expect. If you can explain this page, you are ready for the next
level.

## Learning objectives

- Run a test file and read a pass and a failure.
- Choose a test at the limit of a rule, where mistakes hide.

## Explanation

| Part | In the example |
| --- | --- |
| The code under test | `standard_shipping` in [`shipping.py`](examples/shipping.py) |
| A test | A method whose name starts with `test` |
| An assertion | `assertEqual(first, second)`: the test fails when they are different |
| The runner | `python -m unittest`, which finds files named `test*.py` and runs every test in them |

The rule of the shop is: standard shipping costs 4.90, and is free for orders of 50.00 or more.

```python
def standard_shipping(order_total):
    if order_total >= Decimal("50.00"):
        return Decimal("0.00")
    return Decimal("4.90")
```

[`test_shipping.py`](examples/test_shipping.py) has three tests: an order below the limit, one above it, and one **exactly at** the
limit.

## Example

```bash
cd 02-evaluation/00-prerequisites/examples
python -m unittest
```

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

Each dot is a test that passed. Now break the code: in `shipping.py`, change `>=` to `>`, and run the tests again.

```text
.F.
======================================================================
FAIL: test_order_of_exactly_50_is_free (test_shipping.StandardShipping.test_order_of_exactly_50_is_free)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "/home/user/lele-ai/02-evaluation/00-prerequisites/examples/test_shipping.py", line 15, in test_order_of_exactly_50_is_free
    self.assertEqual(standard_shipping(Decimal("50.00")), Decimal("0.00"))
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: Decimal('4.90') != Decimal('0.00')

----------------------------------------------------------------------
Ran 3 tests in 0.001s

FAILED (failures=1)
```

Read a failure in this order:

1. **The name of the test:** `test_order_of_exactly_50_is_free` already says which rule is broken.
2. **The last line:** the function returned `4.90`, and the test expected `0.00`.
3. **The line number:** where the comparison is.

The other two tests still pass. Without the test at the limit, nobody would notice the mistake. Change `>` back to `>=`, and all three
pass again.

### Why a model needs more than this

This function gives the same result every time, so one test and one exact value are enough. A model can word the same answer in many
ways, and can be right today and wrong in the next call. The next level keeps the idea of a test and changes two things: a **rule**
replaces the exact value, and a **score over many questions** replaces a single pass.

## Common mistakes

- **Changing the test until it passes.** First decide which one is wrong: the code or the test.
- **Testing only easy values.** Test the limits too.
- **A name such as `test_1`.** A good name explains the failure before you open the file.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--one-test-one-failure-one-fix).

## Further reading

- [Python: unittest](https://docs.python.org/3/library/unittest.html)
