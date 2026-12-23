# Designing tools, and the errors they return

The model never sees your code. It sees a name, a description, the arguments, and the results. If they say nothing, a very good function is
useless.

## Learning objectives

- Write names, descriptions, and arguments that a model understands.
- Return errors that say what to do next.
- Measure if a change in the tools helped.

## Explanation

[`compare_tools.py`](../examples/compare_tools.py) has the same data behind two sets of tools:

| | Careless | Clear |
| --- | --- | --- |
| Name | `query`, `fetch`, `texts` | `search_products`, `get_order`, `get_reviews` |
| Description | "Queries the data." | "Find products with their code, price, and stock." |
| Argument | `x`, a text | `order_id`, "The number of the order, such as 1042" |
| Result | `{"p": "39.90 EUR", "s": 5}` | `{"code": ..., "name": ..., "price": ..., "stock": ...}` |
| Error | `error` | "This customer has no order 1050. Their orders: 1042, 1044." |

You would complain about the first column in a code review. A model has it worse: it cannot open the function to look.

### An error is a message to the model

A program stops at an error. An agent reads it and tries again, so write what a person would need:

1. What was wrong: "No product contains 'umbrella'."
2. What is possible: "The shop sells: LeLe mug, Metal mug, ..."

Two kinds of error must **not** reach the model with their details. An unexpected exception can contain a path, a query, or a password, so
`run_tool` writes it to the log and tells the model only "The tool failed. Do not try it again." And an error must not reveal what the user may not
know: an order of another customer looks the same as an order that does not exist.

## Example

Twelve questions, with both sets. This takes about 7 minutes, because the careless tools cause many calls. `python compare_tools.py 3` runs only
the first three questions.

```bash
python compare_tools.py
```

The last line of each set:

```text
careless
  correct: 2 of 12, tool calls: 59, errors: 58
clear
  correct: 11 of 12, tool calls: 16, errors: 2
```

- It is the same model, and the same data. Only the texts around the functions changed, and what `search_products` accepts.
- With the careless tools, 58 of 59 calls failed. The model guessed values for `x`, read `error`, and guessed again until the limit of steps.
- The two errors of the clear tools were useful: the shop has no umbrellas, and the customer has no order 1050.

This is one run with 12 questions, and an AI assistant drafted them. The difference is large enough to believe, but an exact "11 of 12" can change on your
computer.

The one that failed is a mistake in the design too. "What did I buy in order 1044?" got the answer "You bought the product with code BOT-750",
because `get_order` returns only the code. You repair it in the exercise.

## Common mistakes

- **One tool for each function that you already have.** Design for the questions. Two calls that always go together can be one tool.
- **Too many tools.** Every definition is sent in every step, and similar tools are easy to confuse.
- **Returning a complete database row.** It fills the context, and can include data that the user must not see.
- **Longer instructions to repair a bad tool.** Repair the tool.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--designing-tools).

## Further reading

- [Anthropic: Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
