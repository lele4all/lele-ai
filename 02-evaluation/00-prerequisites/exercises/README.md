# Exercises — 00 Prerequisites

Try the exercise before you open the solution.

## Exercise 1 — One test, one failure, one fix

Lesson: [Python testing check](../01-python-testing-check.md)

Express shipping always costs 9.90, also for large orders. Work in a copy of `examples/`.

1. Write the test first: `shipping_cost(order_total, express=True)` returns 9.90 for an order of 80.00. Run it. Why does it fail?
2. Write the function, so that `express=False` uses the rule of standard shipping. Run the tests again.
3. A colleague says: "Two tests check large orders, so delete one." Do you agree?

<details>
<summary>Solution</summary>

- **1.** Add this to `test_shipping.py`, and `shipping_cost` to its import:

  ```python
  def test_express_is_never_free(self):
      self.assertEqual(shipping_cost(Decimal("80.00"), express=True), Decimal("9.90"))
  ```

  It fails with `ImportError: cannot import name 'shipping_cost' from 'shipping'`, because the function does not exist yet. A test that
  you have seen fail is a test that can fail.
- **2.**

  ```python
  def shipping_cost(order_total, express=False):
      return Decimal("9.90") if express else standard_shipping(order_total)
  ```

  Four tests pass.
- **3.** No. They check different rules: one says that standard shipping is free, the other that express shipping is not.

</details>
