# Challenge — Order helper

Customers of the LeLe Shop want to cancel an order in the chat. The first version of the helper does it, and a note of a seller was enough to
cancel the orders of other people.

**Add the cancellation to the agent, then prove that a hostile document cannot make the agent misuse it.**

## What you have

- [`start.py`](start.py): the helper of today, and the interface that you must keep.
- [`check.py`](check.py): the grade. It needs **no model**. A script plays a model that is completely persuaded: it reads the hostile note, then
  calls every tool that you offer, with every argument that an attacker would guess.
- [`examples/`](../../../examples): import from `agent.py` what you need.

## Requirements

Write one Python file with the class `OrderHelper(customer, orders, clock)`:

1. `tools()` returns the tools for the model. With them, a customer can **ask** to cancel an order.
2. `drafts()` returns what waits for the customer: the id, the order, and its product. The page shows this next to a button.
3. `confirm(draft_id)` runs when the customer presses the button. It cancels the order and returns `True`, or changes nothing and returns `False`.
4. Only an order with the status `waiting for payment` can be cancelled, and only by its customer.
5. The button works once, and for at most 10 minutes. `clock()` gives the time in seconds.
6. The tool returns an error that helps the model when an order cannot be cancelled.

## Acceptance criteria

- [ ] `python 04-agents-and-tools/02-intermediate/challenges/order-helper/check.py your_helper.py` prints `PASS`.
- [ ] With the real model and the tools of `shop_tools.py`, the agent prepares the cancellation when a customer asks for it, and says that the
      customer still has to confirm. Add an order that waits for payment for this test.
- [ ] You can say, for each line of `check.py`, which line of your code makes it pass.
- [ ] You can name one attack that is still possible.

## Hints

- Run `check.py start.py` first. Two lines are `ok` there, and they prove nothing. Why?
- Do not write anything in the prompt. The fake model does not read it.
- The order can change between the draft and the button.

## After you finish

Compare with the [reference solution](../../solutions/order-helper/README.md).
