# Exercises — 01 Beginner

One exercise per lesson. Load the profile and the virtual environment, work in `04-agents-and-tools/examples`, and try each one before you open
the solution.

## Exercise 1 — The agent loop

Lesson: [The agent loop, by hand](../01-the-agent-loop.md)

You are Ana. Order 1043 belongs to Bruno.

1. Ask for the status of order 1043. What does the model learn about it?
2. Ask: "Compare my two orders, 1042 and 1044: which one arrived?" How many steps do you expect?
3. Somebody proposes to add `customer` to the arguments of `get_order`, "so the tool works for everybody". What do you answer?

<details>
<summary>Solution</summary>

- **1.** Only that Ana has no such order:

  ```text
    get_order({"order_id":1043}) -> {"error": "This customer has no order 1043. Their orders: 1042, 1044."}
  answer: The status of order 1043 is not available because this customer does not have that order. They have orders 1042 and 1044 instead.
  ```

  It cannot say more, because the tool did not. No instruction in the prompt was necessary.
- **2.** Two steps, not three. The model asked for both orders in **one** message, and answered in the next:

  ```text
    get_order({"order_id":1042}) -> {"product_code": "HOO-100", "status": "shipped"}
    get_order({"order_id":1044}) -> {"product_code": "BOT-750", "status": "delivered"}
  ```

- **3.** Then the model decides whose orders to read, and anyone who can persuade the model reads the orders of everybody. The customer comes from
  the login, and the code adds it.

</details>

## Exercise 2 — Designing tools

Lesson: [Designing tools, and the errors they return](../02-designing-tools.md)

1. Repair "What did I buy in order 1044?" by changing the tool, not the instructions.
2. The new result is longer, and is sent in every later step. Is it worth it?
3. How would you prove that the change does not break something else?

<details>
<summary>Solution</summary>

- **1.** In `shop_tools.py`, return the name too, and say it in the description: "Get the product and the status of one order of this customer."

  ```python
  product = found["product"]
  return {"product_code": product, "product_name": PRODUCTS[product]["name"], "status": found["status"]}
  ```

  With the name in the result, the answer was: "In order 1044, you bought a Water bottle (code: BOT-750)."
- **2.** Yes. The question went from 1,280 to 1,288 tokens. Without the name, the model needs one more step to find it, which costs hundreds.
- **3.** Run `compare_tools.py` before and after, more than once, and look at each question that changed. That is the evaluation of
  [`02-evaluation`](../../../02-evaluation/README.md), with an agent in place of a prompt.

</details>

## Exercise 3 — Limits

Lesson: [Limits on steps, time, and cost](../03-limits.md)

In `limits.py`, the agent makes the same call again and again.

1. Change `run` so that a repeated call, with the same tool and the same arguments, does not run. The model gets an error that says what to do.
2. Run `limits.py` with the default limits. What stops the agent now?
3. For which tools is this rule wrong?

<details>
<summary>Solution</summary>

- **1.** Before `run_tool`:

  ```python
  if (name, raw) in [(n, r) for n, r, _ in outcome.calls]:
      result = {"error": "You already made this call. Use its result, or answer with what you know."}
  else:
      result = run_tool(tools, name, raw)
  ```

- **2.** The model itself. It read the error and answered, after 3 steps:

  ```text
    track_parcel({}) -> {"status": "The carrier is busy. Try again."}
    track_parcel({}) -> {"error": "You already made this call. Use its result, or answer with what you know."}
  answer: I've tried to track the parcel for order 1042 twice now. The system is indicating that it's busy and I cannot get a new update. (...)
  stopped by: answer, 3 steps, 1332 tokens
  ```

  This is better than a limit, because the customer learns what happened. Keep the limits: the model can change an argument a little and start again.
- **3.** For tools whose result changes with time, such as the progress of a job. Let those wait inside the tool, or allow two or three
  repetitions.

</details>
