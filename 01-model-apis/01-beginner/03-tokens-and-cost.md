# Tokens, the context window, and cost

Models do not read letters or words. They read **tokens**, and tokens decide three things: what fits, how long you wait, and
what you pay.

## Learning objectives

- Measure the tokens of a text instead of guessing.
- Recognize an answer that was cut, and an input that was cut.
- Estimate the monthly cost of a feature.

## Explanation

A **token** is a piece of text, such as a common word, part of a rare word, or a symbol. Each model has its own way to split text,
so the same text has different counts in different models.

The **context window** is the most tokens a model can handle in one call: the input **and** the answer together. Our local
setup uses 4,096 tokens, because a larger window needs more memory. Hosted models often offer far more.

Hosted providers charge per token, usually with a higher price for output than for input. The local model is free, but it
takes time and memory for each token.

## Example

### Count, cut, and overflow

[`examples/tokens.py`](examples/tokens.py) reads the counts from `usage`:

```bash
python 01-model-apis/01-beginner/examples/tokens.py
```

```text
--- tokens in different texts
  7 tokens,  40 characters: Opened sticker packs cannot be returned.
 16 tokens,  53 characters: Pacotes de adesivos abertos não podem ser devolvidos.
 13 tokens,  18 characters: LELE-STK-000184-XZ
 14 tokens,  38 characters: {"product": "LeLe mug", "quantity": 2}
```

The Portuguese sentence says the same thing with **more than twice the tokens**. Codes and JSON are expensive too. A rule such as
"four characters per token" works for plain English and fails elsewhere, so measure your own data.

```text
--- an answer that reaches the limit
'A cozy sticker shop is usually surrounded by walls lined with shelves stacked high with'
finish_reason: length | output tokens: 15
```

The answer is cut in the middle, and only `finish_reason` says so.

```text
--- a conversation larger than the context window
100 sentences, 1568 input tokens: 7315
400 sentences, 35 input tokens: UNKNOWN
```

Look at the last line. The script said "the warehouse code is 7315", then sent 400 sentences, then asked for the code. That is
about 6,000 tokens and does not fit. Ollama **removed the older messages without an error**: the model received 35 tokens and
never saw the code.

Hosted providers often refuse such a request with an error, which is easier to notice. In both cases the lesson is the same:
**your program must know how large its input is**. Compare `usage.prompt_tokens` with what you expect.

### Estimate the cost

[`examples/cost.py`](examples/cost.py) calls no model. It multiplies tokens by example prices:

```python
def monthly_cost(price, calls, input_tokens, output_tokens):
    return calls * (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000
```

```text
small hosted model   | short prompt                | $     2.10 a month
small hosted model   | long history in every call  | $    19.50 a month
small hosted model   | model reasons first         | $    23.10 a month
larger hosted model  | short prompt                | $    42.00 a month
larger hosted model  | long history in every call  | $   390.00 a month
larger hosted model  | model reasons first         | $   462.00 a month
```

The question is the same in all six lines: 1,000 calls a day for 30 days. The history you resend and the reasoning you do not
see can cost more than the choice of model. The prices are examples from December 2026, so check your provider's page.

**Cost:** this lesson is free. Before you use a hosted profile, set a spending limit in the provider's console.

## Common mistakes

- **Counting only the question.** The system message, the history, and the documents are input too, in every call.
- **Setting a very high output limit "to be safe".** It also raises the worst case for time and cost.
- **Assuming that an overflow is an error.** Here it was silent.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--tokens-and-cost).

## Further reading

- [Ollama: context length](https://github.com/ollama/ollama/blob/main/docs/context-length.mdx)
- [ADR-0003: the memory budget of these lessons](../../docs/adr/0003-local-models-and-provider-profiles.md)
