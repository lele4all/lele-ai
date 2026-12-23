# Reference solution — Ticket prompts

Try the [challenge](../../challenges/ticket-prompts/README.md) first. This is one solution, not the only one.

```bash
python 02-evaluation/02-intermediate/solutions/ticket-prompts/classify.py --runs 2
```

```text
prompt a: 33 of 80 correct; {'damaged -> product_question': 20, 'delivery -> product_question': 12, 'payment -> product_question': 12, 'delivery -> damaged': 1, 'payment -> delivery': 2}
prompt b: 56 of 80 correct; {'damaged -> product_question': 15, 'delivery -> product_question': 5, 'delivery -> damaged': 2, 'payment -> product_question': 1, 'payment -> invalid': 1}
difference: +29 points
b is better in: ticket-01, ticket-02, ticket-06, ticket-07, ticket-09, ticket-11, ticket-13, ticket-14, ticket-15, ticket-19, ticket-22, ticket-25, ticket-26, ticket-27, ticket-30, ticket-31, ticket-35, ticket-38, ticket-39
b is worse in: ticket-10
luck alone gives a difference this large in 0.0% of the shuffles
```

`0.0%` is rounded. It means that almost none of the 10,000 shuffles gave a difference this large, not that it is impossible.

## The recommendation

> Use prompt B: it was right in 70% of the answers, and prompt A in 41%. It was better for 19 tickets and worse for one, which luck almost
> never explains. Do not use it without a person yet, because it still calls most damaged items a product question. Those are the customers
> who are waiting for help. We tested 40 short messages in English that we wrote ourselves, so try it with real messages before you decide.

## What the confusion shows

| Real category | Most common mistake | A (of 20) | B (of 20) |
| --- | --- | --- | --- |
| `damaged` | `product_question` | 20 | 15 |
| `delivery` | `product_question` | 12 | 5 |
| `payment` | `product_question` | 12 | 1 |

Prompt A gives only the names, and the model puts almost everything that mentions a product in `product_question`. It failed **every**
damaged item. One line of description for each category repaired payments almost completely, and damaged items only a little.

The total of B, 70%, looks acceptable. The row `damaged` does not. This is why the challenge asks for the confusion, and not only for a
score.

## Decisions in the code

- **`invalid` is a category of its own.** One reply of prompt B was not a category. Counting it as wrong is simple and honest. A schema
  with an `enum` would prevent it, as in [structured output](../../../../01-model-apis/02-intermediate/01-structured-output.md).
- **`send` is a parameter,** so the test in [`test_examples.py`](../../../tests/test_examples.py) needs no model.
- **`compare.py` counts each ticket once,** with its share of correct runs.

## If you wrote a third prompt

You read the mistakes on these 40 tickets and wrote a prompt that repairs them. A better score on the same tickets is then expected, and
does not show that the prompt is better for new ones. Label new tickets, and use them only for the final comparison.

## Interview talking points

- The question was not "which score is higher" but "is the difference larger than the noise".
- An average of 70% hid a category with 25% correct answers. The mistakes decided the recommendation, not the total.
- The result has a limit, and I said it before someone asked.
