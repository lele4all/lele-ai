# Exercise — 00 Prerequisites

Lesson: [Tool call check](../01-tool-call-check.md)

Give the model a second tool, `get_price(code)`, next to `get_stock`. Guess the requests for each question before you run it:

1. "How much is MUG-350?"
2. "Is HOO-100 in stock, and how much is it?"
3. "How much is the hoodie?"

<details>
<summary>Solution</summary>

Copy `TOOL`, change the name and the description, and send both in `tools`. The result here:

| Question | Requests |
| --- | --- |
| 1 | `get_price({"code":"MUG-350"})` |
| 2 | `get_stock({"code":"HOO-100"})` and `get_price({"code":"HOO-100"})`, in the same message |
| 3 | None: "I don't know which specific hoodie you are referring to. Could you please provide the product code (...)" |

- In question 2, one message has **two** requests. Code that reads only `tool_calls[0]` loses one, and the next call fails because a request has
  no result.
- In question 3, the model did well, and the customer did not: nobody knows product codes. The assistant needs a tool that finds a product by
  its name. That is lesson 1 of the next level.

</details>
