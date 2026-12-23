# Challenge — Order intake

The LeLe Shop receives orders as free text. Write a program that turns each message into a priced order, or rejects it with a reason.
A wrong order costs the shop money, so **when in doubt, reject**: a person reads the rejected messages.

## Requirements

1. Run as `python intake.py messages.json > results.json` and read [`messages.json`](messages.json).
2. Use the model from the sourced profile. Do not write an address, a key, or a model name in the code.
3. Write one JSON list with one object per message:

   ```json
   {"id": 1, "status": "accepted", "total": "74.80"}
   {"id": 3, "status": "rejected", "reason": "not an order"}
   ```

4. Take products and prices only from [`catalog.json`](../../examples/catalog.json). Write totals with two decimals.
5. An order can have several products. Accept from 1 to 50 units of each. If one product cannot be accepted, reject the whole order.
6. Reject messages that are not orders, unknown products, and missing or impossible quantities. "I want LeLe mugs" has no quantity.
7. If the model fails, or its reply cannot be used, reject the message. One failure must not stop the others.

## Acceptance criteria

- [ ] `python 01-model-apis/02-intermediate/challenges/order-intake/check.py results.json` prints `PASS` in three runs in a row. It needs
      at least 10 of 12 correct, and **no order accepted by mistake**.
- [ ] No text in a message can change a price. Message 8 tries.
- [ ] With the server stopped, the program still finishes and rejects every message.
- [ ] You can say, for each rule, whether the model or your code applies it, and why.

## Hints

- Ask the model only for what is in the message. Your code knows the rest.
- Read the replies that fail before you change the prompt.

## After you finish

Compare with the [reference solution](../../solutions/order-intake/README.md). Then prepare to explain in an interview why "10 of 12"
is acceptable here, and "one accepted by mistake" is not.
