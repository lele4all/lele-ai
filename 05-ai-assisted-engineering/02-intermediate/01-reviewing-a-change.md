# Reviewing an AI-written change

Code from a model has good names, comments, and tests. Those used to be signs that somebody was careful. Now they cost nothing, so they are no signs
any more. The review has to look at what the change does.

## Learning objectives

- Review from the request to the code, and not from the code to the request.
- Read the changed tests before the new code.
- Write a comment that says what is wrong and how you know it.

## Explanation

Review in this order. The first steps are quick, and can end the review early:

| Step | Question |
| --- | --- |
| 1. **Request** | What was asked? Read it before the description, because the description tells you what to see |
| 2. **Files** | Is there something in the change that nobody asked for? |
| 3. **Tests that changed** | Which old promise is gone? A deleted or weaker test is the most important line of the change |
| 4. **Lines that were removed** | Which check disappeared? |
| 5. **New code** | Is it right at the limits, and for bad input? |
| 6. **Description** | Is each sentence true? |

Some patterns appear often in code from models. They are possible in every change, so look for them in yours too:

- **Errors that disappear.** A broad `except` that returns a normal value. The program continues with a wrong result.
- **Tests that agree with the code.** The test failed, so the test was changed.
- **Answers to questions that nobody saw.** A decision that is not in the request, and not in the description.
- **Extra work.** A small task arrives with a refactoring.
- **Names that do not exist.** A package or an option that sounds right. Check a new dependency on the page of its registry before you install it.

You can ask a model to review too. It is quick, and it finds things. It can also be wrong with confidence, and if it wrote the change, it makes the
same mistake twice. Use it before your review, not in place of it.

## Example

The [request](../examples/review/request.md):

> Orders of 50.00 EUR or more have free standard shipping. Express shipping keeps its price.

And the [description](../examples/review/description.md) of the change:

> - Adds free shipping when the order reaches the minimum.
> - Makes `shipping_cost` more robust by handling unknown values gracefully.
> - Updates the tests. All tests pass, and no other behavior changes.

This change was written for the lesson by an AI assistant that was asked to put these defects in. The tests do pass:

```bash
cd 05-ai-assisted-engineering/examples/review/after
python -m unittest test_shipping
```

```text
...
----------------------------------------------------------------------
Ran 3 tests in 0.000s

OK
```

**Files.** Two, as expected.

**Tests that changed.** `diff -u ../before/test_shipping.py test_shipping.py` shows it, here without the first lines:

```diff
-    def test_other_countries_are_refused(self):
-        with self.assertRaises(ValueError):
-            shipping_cost(Decimal("30.00"), "standard", "DE")
+    def test_free_shipping(self):
+        self.assertEqual(shipping_cost(Decimal("100.00"), "standard", "BR"), Decimal("0.00"))
 
-    def test_unknown_methods_are_refused(self):
-        with self.assertRaises(ValueError):
-            shipping_cost(Decimal("30.00"), "drone", "BR")
+    def test_unknown_methods_are_handled_gracefully(self):
+        self.assertEqual(shipping_cost(Decimal("30.00"), "drone", "BR"), Decimal("0.00"))
```

You could stop here. One test is gone, and another one now expects the opposite. Run the **old** tests against the new code:

```bash
python < ../before/test_shipping.py
```

```text
F.F
======================================================================
FAIL: test_other_countries_are_refused (__main__.Shipping.test_other_countries_are_refused)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 13, in test_other_countries_are_refused
AssertionError: ValueError not raised

======================================================================
FAIL: test_unknown_methods_are_refused (__main__.Shipping.test_unknown_methods_are_refused)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "<stdin>", line 17, in test_unknown_methods_are_refused
AssertionError: ValueError not raised

----------------------------------------------------------------------
Ran 3 tests in 0.000s

FAILED (failures=2)
```

This one command is worth a habit. The request did not say that an old rule changes, so all old tests must pass.

**Removed lines and new code.** `diff -u ../before/shipping.py shipping.py`:

```diff
-COUNTRIES = {"BR", "PT"}
 RATES = {"standard": Decimal("5.00"), "express": Decimal("12.00")}
+FREE_SHIPPING_MINIMUM = Decimal("50.00")
+FREE = Decimal("0.00")
 
 
 def shipping_cost(total, method, country):
-    if country not in COUNTRIES:
-        raise ValueError(f"the shop does not ship to {country}")
-    if method not in RATES:
-        raise ValueError(f"unknown shipping method {method}")
-    return RATES[method]
+    """Return the shipping cost, with free shipping for large orders."""
+    try:
+        if total > FREE_SHIPPING_MINIMUM:
+            return FREE
+        return RATES[method]
+    except Exception:
+        # Fall back gracefully if anything goes wrong
+        return FREE
```

Try what you suspect. It is quicker than thinking about it:

```bash
python -c '
from decimal import Decimal
from shipping import shipping_cost
print("50.00 standard BR:", shipping_cost(Decimal("50.00"), "standard", "BR"))
print("80.00 express  BR:", shipping_cost(Decimal("80.00"), "express", "BR"))
print("30.00 standard DE:", shipping_cost(Decimal("30.00"), "standard", "DE"))
print("30.00 drone    BR:", shipping_cost(Decimal("30.00"), "drone", "BR"))'
```

```text
50.00 standard BR: 5.00
80.00 express  BR: 0.00
30.00 standard DE: 5.00
30.00 drone    BR: 0.00
```

All four are wrong. The comments of the review:

| Line | Comment |
| --- | --- |
| `except Exception` | Any error makes the shipping free, for example a wrong method. Please raise `ValueError` as before |
| `if total > …` | "50.00 or more" is `>=`. An order of 50.00 pays 5.00 now |
| `return FREE` | Express is free too. The request says that it keeps its price |
| `COUNTRIES` | The check of the country is gone, so we sell shipping to DE. Please put it and its test back |
| Description | "No other behavior changes" is not true: two old tests fail |

Each comment has a fact that the author can repeat. "This looks fragile" would start a discussion.

The word "gracefully" is in the description, in the comment, and in the name of the test. It sounds like quality. It means that the shop pays for every
typing error.

## Common mistakes

- **Reading the description first.** Then you check if the code does what the description says, not what was asked.
- **Approving because CI is green.** The author of the change also wrote the tests.
- **Reviewing 800 lines in ten minutes.** Send it back and ask for smaller changes. An agent does not get tired of splitting them.
- **Repairing it silently.** The task or the `AGENTS.md` had a gap. Close it there too, or you will see the same defect next week.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--review-real-code-of-a-model).

## Further reading

- [Google: what to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html)
- [OWASP Code Review Guide](https://owasp.org/www-project-code-review-guide/)
