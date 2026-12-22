# 01 — Model APIs

Call a language model from code, understand what you send and what you pay for, and get output a program can use.

## Levels

The lessons are not written yet. This outline lists what each level will contain
([ADR-0011](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0011-repository-creation-and-work-in-progress-limit.md)).

| Level | You will be able to |
| --- | --- |
| 00 — Prerequisites | Run a small model on your computer and read an HTTP exchange |
| 01 — Beginner | Send messages to a model, count tokens, estimate cost, and explain why answers vary |
| 02 — Intermediate | Get validated JSON, let the model request a function, handle slow or failed calls, and change provider without changing your code |
| Interview preparation | Explain tokens, context, structured output, and tool calls |

Level `03-advanced` (caching, routing, and cost control) is planned after the first milestone.

## Planned lessons

### 00 — Prerequisites

1. Set up the local model and its profile.
2. HTTP and JSON check: read a request and a response.

### 01 — Beginner

1. Your first call, with curl.
2. Messages, roles, and context, from Python.
3. Tokens, the context window, and cost.
4. Why the same question gets different answers.

### 02 — Intermediate

1. Structured output, validated before use.
2. Tool calls: the model asks, your code decides.
3. Streaming, timeouts, and retries.
4. Switching providers: one format, its limits, and an adapter.

Challenge: turn free-text order messages into validated orders, and reject the ones that cannot be trusted.
