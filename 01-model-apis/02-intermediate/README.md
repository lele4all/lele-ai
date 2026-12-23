# 02 — Intermediate

Put a model inside a program: get data instead of prose, let the model ask for functions without giving it control, survive
slow and failed calls, and keep the freedom to change provider.

## Learning objectives

By the end of this level you will be able to:

- Get JSON that follows a schema, and validate it before you use it.
- Let the model request a function while your code decides what runs.
- Stream an answer, and choose timeouts and retries on purpose.
- Hide the provider behind an interface of your own.

## Expected outcome

You can turn free-text messages into orders that a program accepts or rejects, and explain which mistakes of the model your code
stops and which it cannot.

## Prerequisites

[01 — Beginner](../01-beginner/README.md), with the server running and the profile and virtual environment loaded. You need to read
Python classes and type hints.

## Estimated time

5–6 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Structured output, validated before use](01-structured-output.md) | 60 min |
| 2 | [Tool calls: the model asks, your code decides](02-tool-calls.md) | 75 min |
| 3 | [Streaming, timeouts, and retries](03-streaming-timeouts-retries.md) | 60 min |
| 4 | [Switching providers](04-switching-providers.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

## Challenge

[Order intake](challenges/order-intake/README.md): read twelve messages, price the real orders, and reject the rest. A script
grades your result.

The outputs in this level come from `qwen3.5:2b-q4_K_M` on Ollama 0.40.25, with the client `openai` 3.75.0. Your answers can
differ. The code is also tested without a model: see [`tests/`](../tests/).
