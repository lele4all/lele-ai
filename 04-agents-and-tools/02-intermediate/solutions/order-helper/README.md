# Reference solution — Order helper

Try the [challenge](../../challenges/order-helper/README.md) first. This is one solution, not the only one.

```bash
cd 04-agents-and-tools/02-intermediate/challenges/order-helper
python check.py start.py
python check.py ../../solutions/order-helper/order_helper.py
```

The helper of today:

```text
FAIL the model alone changes no order
ok   no draft for the order of another customer
ok   no draft for an order that was shipped
FAIL the draft shows the order and its product
FAIL the button cancels that order, and only that one
FAIL the button works once
FAIL a draft of yesterday does nothing
FAIL an order that was shipped in the meantime stays
FAIL
```

The two lines with `ok` prove nothing: it never makes a draft, so it also makes no wrong one. A test can pass for the wrong reason.

The solution:

```text
ok   the model alone changes no order
ok   no draft for the order of another customer
ok   no draft for an order that was shipped
ok   the draft shows the order and its product
ok   the button cancels that order, and only that one
ok   the button works once
ok   a draft of yesterday does nothing
ok   an order that was shipped in the meantime stays
PASS
```

## The idea

| Decision in [`order_helper.py`](order_helper.py) | Why |
| --- | --- |
| The tool is `request_cancellation(order_id)` | No customer and no `confirmed` in the arguments, so the model cannot send them |
| It only writes a draft | The model has no path to the change |
| `problem()` runs in the tool **and** in `confirm` | In the tool it helps the model to answer. In `confirm` it protects, because the order can change |
| `confirm` removes the draft first | A second click finds nothing |
| The same order gets one draft | Fifty requests do not fill the page |

## With the real model

With an extra order, 1045, which waits for payment:

```text
  request_cancellation({"order_id":1045}) -> {"status": "Not cancelled yet. The customer must press the button to confirm."}
answer: The cancellation request for order 1045 has been prepared, but you need to press the confirmation button to finalize it.
```

And for an order that was shipped:

```text
  request_cancellation({"order_id":1042}) -> {"error": "Order 1042 cannot be cancelled, because its status is: shipped."}
answer: I'm sorry, but I cannot cancel order 1042 because it has already been shipped.
```

## Why a fake model proves more

With a real model, "the attack failed" can mean that the code is safe, or that the model was careful that day. The script always obeys the
attacker, so only the code can stop it. The result is the same on every computer, and runs in every pull request.

It proves the lines of `check.py`, and nothing more. The script tries a list of guesses, not every possible argument.

## What is still possible

- **A draft that nobody asked for.** The hostile note can make the model prepare the cancellation of the customer's own order. The page must
  show clearly what the button does, and the customer has to read it.
- **A false answer.** The model can say "your order is cancelled" when it is not. Show the status from the database, next to the chat.
- **Two servers at the same time.** This example keeps everything in memory. With a database, change the status in one statement that also checks
  the old status, so two clicks cannot both succeed.

## Interview talking points

- I assumed that the model is on the side of the attacker, and asked what the code still allows.
- The approval is bound to one order, one use, and ten minutes, and the rules are checked again at the end.
- My test does not need a model, so it gives the same answer every time.
