# Tool call check

An agent is only as good as the requests its model makes. Some models never ask for a tool, some ask for one to say good morning, and some send
arguments that do not exist. Find out in half a minute, before you look for the error in your own code.

## Learning objectives

- Test if a model asks for a tool at the right moment.
- Read the request that the model sends.

## Explanation

The model never runs a tool. You send a list of tools with the question, and the model answers with **text**, or with a **request**: the name
of a tool and its arguments as JSON. For this, a model must be trained to write such requests, and the server must understand them. That is what
"supports tools" means in a list of models.

[`check_tools.py`](examples/check_tools.py) sends five questions with one tool, `get_stock(code)`:

| Questions | The right behavior |
| --- | --- |
| 3 about the stock of a product | One request, with the exact code |
| 2 that need no data | No request |

The second kind is easy to forget. A model that always asks for a tool also passes a test that only has questions about stock.

## Example

```bash
cd 04-agents-and-tools/00-prerequisites/examples
python check_tools.py
```

```text
ok    How many units of MUG-350 are in stock?
      get_stock({"code":"MUG-350"})
ok    Is the hoodie HOO-100 available?
      get_stock({"code":"HOO-100"})
ok    I want to buy three units of BOT-750. Do you have enough?
      get_stock({"code":"BOT-750"})
ok    Good morning!
      no tool
ok    Write one sentence that thanks a customer for an order.
      no tool

5 of 5 correct, 4 needed
```

The check compares the arguments, not only the name of the tool. A request for `get_stock` with the code `hoodie` is also a failure.

Five questions are a check that things work, not an evaluation. If you want to choose between two models, write a dataset, as in
[`02-evaluation`](../../02-evaluation/README.md).

## Common mistakes

- **Thinking that the tool ran.** Nothing happened yet: `check_tools.py` does not even have a stock.
- **Testing only questions that need the tool.**
- **Trusting the label.** "Supports tools" says that the format works, not that the model chooses well.

## Exercise

Do [the exercise](exercises/README.md).

## Further reading

- [Ollama: tool calling](https://docs.ollama.com/capabilities/tool-calling)
