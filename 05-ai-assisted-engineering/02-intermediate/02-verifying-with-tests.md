# Verifying it with tests

"All tests pass" is a sentence about the tests as much as about the code. Before you trust it, ask: would they fail if the code were wrong?

## Learning objectives

- Explain why coverage does not show that tests are good.
- Break the code on purpose, and see which change no test notices.
- Say what this method cannot find.

## Explanation

If one model writes the code and the tests in the same session, both come from the same understanding of the task. If it is wrong, the tests
confirm it. Three ways to get independent tests:

1. **From the request.** Write the expected values before you read the code, as in the [acceptance criteria](../01-beginner/02-describing-a-task.md).
2. **From before.** The old tests, without changes, against the new code.
3. **From the code.** Break it in small ways, one at a time, and run the tests. This is **mutation testing**. A change that no test notices shows a line
   that nobody protects.

**Coverage** counts the lines that ran. It does not know if somebody looked at the result.

## Example

[`weak_tests.py`](../examples/coupons/weak_tests.py) runs every line of [`coupons.py`](../examples/coupons/coupons.py): no coupon, a valid one, an
expired one, and a small order. It looks complete. [`mutate.py`](../examples/mutate.py) makes one small change at a time, such as `>` to `>=`, and runs the
tests again:

```bash
cd 05-ai-assisted-engineering/examples
python mutate.py coupons/coupons.py coupons/weak_tests.py
```

```text
4 of 11 changes were noticed
  not noticed, line 9: today > coupon['last_day']  ->  today >= coupon['last_day']
  not noticed, line 11: total < coupon['minimum']  ->  total <= coupon['minimum']
  not noticed, line 13: total * coupon['percent'] / 100  ->  total * coupon['percent'] * 100
  not noticed, line 13: total * coupon['percent']  ->  total / coupon['percent']
  not noticed, line 13: 100  ->  101
  not noticed, line 14: Decimal('0.01')  ->  Decimal('0.10')
  not noticed, line 14: ROUND_HALF_UP  ->  'ROUND_DOWN'
```

The tests accept a coupon that divides by 10 in place of multiplying. The reason is one line: `assertLess(result, 50)`. Every smaller number is a right
answer. The expired coupon is tested one year later, and not one day later.

[`strong_tests.py`](../examples/coupons/strong_tests.py) checks exact results and both sides of each limit:

```bash
python mutate.py coupons/coupons.py coupons/strong_tests.py
```

```text
10 of 11 changes were noticed
  not noticed, line 14: Decimal('0.01')  ->  Decimal('0.10')
```

The last one needs a look. `quantize` uses only the number of decimals, and `0.01` and `0.10` both have two. The program does exactly the same, so no
test can notice it. This is an **equivalent change**, and it is the reason why 100% is not a goal. Read each line that is left, and decide.

Now the change of the last lesson, with its own tests:

```bash
python mutate.py review/after/shipping.py review/after/test_shipping.py
```

```text
5 of 6 changes were noticed
  not noticed, line 13: total > FREE_SHIPPING_MINIMUM  ->  total >= FREE_SHIPPING_MINIMUM
```

`>` or `>=`: no test knows which one is right, because the test uses 100.00. It is the exact place of the first defect.

But look at the rest. 5 of 6 is a good number for a change with four defects. The tests **do** protect the free express shipping and the free drone,
because they were written to agree with them. Breaking the code can find:

- a line that nobody protects.

It cannot find:

- a rule that is missing in the code, such as the country. There is nothing to break.
- a wrong rule with a test that agrees.

For these you need the request. The two methods together are strong, and one alone is not.

`mutate.py` is a small tool to show the idea, and knows six kinds of changes. For a real project use [mutmut](https://github.com/boxed/mutmut), or a tool for your
language, and only on the files that changed. It runs the tests once for each change, so it is slow.

## Common mistakes

- **Asking the same agent for "more tests".** You get more of the same understanding. Give it the cases, or the list of changes that survived.
- **A percentage as a goal.** People then write tests that run lines, and agents do it even faster.
- **Letting the agent change a test to make it pass.** A change of an old test needs its own reason in the description.
- **Running unknown code to review it, on your computer.** Tests are code too. Read them first, or use the container.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--write-the-change-that-was-asked-for), then the
[loyalty points challenge](challenges/loyalty-points/README.md).

## Further reading

- [mutmut](https://github.com/boxed/mutmut)
- [Python: `unittest`](https://docs.python.org/3/library/unittest.html)
- [Python: `decimal`](https://docs.python.org/3/library/decimal.html), `quantize`
