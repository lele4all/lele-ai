# 01 — Model APIs

Call a language model from code, understand what you send and what you pay for, and get output a program can use. Everything runs on
your own computer; no account is needed.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Run a small model on your computer and read an HTTP exchange | 1–2 h |
| [01 — Beginner](01-beginner/README.md) | Send messages to a model, count tokens, estimate cost, and explain why answers vary | 3–4 h |
| [02 — Intermediate](02-intermediate/README.md) | Get validated JSON, let the model request a function, handle slow or failed calls, and change provider without changing your application | 5–6 h, plus the challenge |
| [Interview preparation](interview/README.md) | Explain tokens, context, structured output, and tool calls | 1–2 h |

Level `03-advanced` (caching, routing, and cost control) is planned after the first milestone.

## How to work through this topic

1. Do the levels in order. Every lesson ends with an exercise.
2. Keep `models/start-ollama.sh` running in one terminal and work in another, with `source models/ollama.sh` and the virtual environment.
3. Run the examples yourself. **Your answers will be worded differently.** Look for the same behavior, not the same text.
4. Finish level 02 with the [order intake challenge](02-intermediate/challenges/order-intake/README.md), then answer the
   [interview questions](interview/README.md) out loud.

The outputs in the lessons are real, including the mistakes of the model. They are often the most useful part.

## Tests

| Command | Needs | Checks |
| --- | --- | --- |
| `python -m unittest discover 01-model-apis/tests` | The Python packages | The lesson code, against a fake server. Runs on every pull request |
| `01-model-apis/tests/run-examples.sh` | The model, and about 3 to 6 minutes | Every example, and the grade of the challenge solution. Runs weekly on GitHub |
