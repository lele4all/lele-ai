# Exercises — 02 Intermediate

One exercise per lesson. Load the profile and the virtual environment first, and try each one before you open the solution. Save your files
in `01-model-apis/02-intermediate/examples/`, or set `PYTHONPATH` to that folder, so that they can import the examples.

## Exercise 1 — Structured output

Lesson: [Structured output, validated before use](../01-structured-output.md)

1. Remove the schema: ask for "the product and the quantity as JSON" in the system message only, without `response_format`. Send "I want the
   LeLe hoodie." and compare the quantity with the lesson.
2. Which check of the lesson would have caught the difference?

<details>
<summary>Solution</summary>

```python
from connection import MODEL, OPTIONS, client

for text in ("I want the LeLe hoodie.", "Could you send me three units of the LeLe mug?"):
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "Extract the product and the quantity as JSON."},
            {"role": "user", "content": text},
        ],
        temperature=0,
        max_completion_tokens=200,
        **OPTIONS,
    )
    print(reply.choices[0].message.content)
```

```text
{
  "product": "LeLe hoodie",
  "quantity": 1
}
{
  "product": "LeLe mug",
  "quantity": 3
}
```

- **1.** The customer gave no quantity, and the model **invented** `1`. In the lesson, the schema allowed `null` and said when to use it, and the
  model returned `null`.
- **2.** None of them. `1` is complete, valid, and acceptable. Checks after the reply cannot find a plausible invention, so you prevent it
  before the call, by giving the model a way to say that the information is missing.

</details>

## Exercise 2 — Tool calls

Lesson: [Tool calls: the model asks, your code decides](../02-tool-calls.md)

1. Add a tool `list_products` with no arguments that returns every product with its id and price.
2. Ask "What do you sell?", "List every product you have, with prices.", and "What is in your catalog?". Does the model use the tool each time?
3. Someone suggests adding a `customer` argument to `get_order_status`, so that the function is "easier to test". What do you answer?

<details>
<summary>Solution</summary>

```python
import tool_calls
from pydantic import BaseModel, ConfigDict


class NoArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


def list_products(arguments, customer):
    return {"products": [{"id": key, **product} for key, product in tool_calls.PRODUCTS.items()]}


tool_calls.TOOLS["list_products"] = ("List every product, with its id and price.", NoArguments, list_products)
tool_calls.TOOL_DEFINITIONS.append(
    {
        "type": "function",
        "function": {
            "name": "list_products",
            "description": "List every product, with its id and price.",
            "parameters": NoArguments.model_json_schema(),
        },
    }
)
for question in ("What do you sell?", "List every product you have, with prices.", "What is in your catalog?"):
    print(question, "->", tool_calls.answer(question, customer="ana"))
```

```text
What do you sell? -> I sell various products, including items like "Product 1" priced at $50 and "Product 2" priced at $75.
  tool: list_products({}) -> {'products': [{'id': 1, 'name': 'LeLe mug', 'price': '12.90'}, {'id': 2, 'name': 'LeLe hoodie', 'price': '49.00'}]}
List every product you have, with prices. -> I have listed every product with its prices: the LeLe mug for $12.90 and the LeLe hoodie for $49.00.
  tool: list_products({}) -> {'products': [{'id': 1, 'name': 'LeLe mug', 'price': '12.90'}, {'id': 2, 'name': 'LeLe hoodie', 'price': '49.00'}]}
What is in your catalog? -> My catalog includes a LeLe mug for $12.90 and a LeLe hoodie for $49.00.
```

- **2.** Not each time. The first answer used no tool and invented the products. Yours may differ.
- **3.** No. The function already receives the customer, from the login. As an argument, it would be written by the model, and any user could
  ask for another customer's order.

</details>

## Exercise 3 — Streaming and retries

Lesson: [Streaming, timeouts, and retries](../03-streaming-timeouts-retries.md)

1. The fake server fails three times with `500` and then recovers. How many retries do you need? Check with `call` from `retries.py`.
2. Your page must answer within 10 seconds, even when the model fails. You want one retry. Which timeout do you choose?
3. A tool sends a confirmation email. The call that follows it times out and is retried. What can go wrong?

<details>
<summary>Solution</summary>

```python
from retries import call

call("three errors, three retries", 500, 500, 500, 200, max_retries=3)
call("three errors, two retries", 500, 500, 500, 200, max_retries=2)
```

```text
three errors, three retries                | requests: 4 |  2.9 s | answer: Hello!
three errors, two retries                  | requests: 3 |  1.4 s | InternalServerError (status 500)
```

- **1.** Three. The user also waited longer, because each pause is longer than the one before.
- **2.** Less than 5 seconds, for example 4. Two attempts take up to 8 seconds, plus the pause between them.
- **3.** If the retry repeats the step that sends the email, the customer gets two. Give the email an identifier, such as the order number, and
  send it only once per identifier.

</details>

## Exercise 4 — Switching providers

Lesson: [Switching providers](../04-switching-providers.md)

Write a third implementation of `ChatModel` that always returns the same text, and use it to test `describe_product` without a model.

<details>
<summary>Solution</summary>

```python
from providers import Reply, describe_product


class FixedModel:
    def reply(self, system, user, max_tokens):
        self.question = user
        return Reply(text="A mug.", input_tokens=1, output_tokens=1, complete=True)


model = FixedModel()
assert describe_product(model, "LeLe mug").text == "A mug."
assert "LeLe mug" in model.question
print("ok")
```

The test runs in milliseconds, gives the same result every time, and needs no server. It checks **your** code: that the product name reaches
the model and that the reply comes back. It says nothing about the quality of real answers.

The class does not inherit from `ChatModel`. A `Protocol` only asks for a method with the right shape.

</details>
