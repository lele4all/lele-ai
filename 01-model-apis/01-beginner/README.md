# 01 — Beginner

Send messages to a model, first with curl and then from Python, and learn the ideas that explain most surprises later:
the model has no memory, it reads tokens, and it chooses among likely answers.

## Learning objectives

By the end of this level you will be able to:

- Call a model over HTTP and read the answer, the reason it stopped, and the token counts.
- Explain why your code must send the conversation again on every call.
- Count tokens, estimate a monthly cost, and recognize an answer or an input that was cut.
- Explain why the same question gets different answers, and what `temperature` and `seed` do.

## Expected outcome

You can write a short Python program that holds a conversation with a model, and say how many tokens it uses and what it would
cost with a hosted provider.

## Prerequisites

[00 — Prerequisites](../00-prerequisites/README.md): the server running, and the profile and the virtual environment loaded.

## Estimated time

3–4 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Your first call](01-your-first-call.md) | 30 min |
| 2 | [Messages, roles, and context](02-messages-and-context.md) | 45 min |
| 3 | [Tokens, the context window, and cost](03-tokens-and-cost.md) | 60 min |
| 4 | [Why the same question gets different answers](04-why-answers-vary.md) | 40 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

The outputs in this level come from `qwen3.5:2b-q4_K_M` on Ollama 0.40.25, with the client `openai` 3.75.0. **Your answers will be
worded differently**, and [lesson 4](04-why-answers-vary.md) explains why.
