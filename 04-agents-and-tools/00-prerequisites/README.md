# 00 — Prerequisites

Before you write an agent, confirm that your model can do the one thing an agent needs: ask for a tool.

## Learning objectives

By the end of this level you will be able to:

- Check that a model asks for a tool with the right arguments, and only when it needs one.
- Say what is different when a model "supports tools".

## Expected outcome

The check prints `5 of 5 correct`, or at least 4.

## Prerequisites

- [`01-model-apis`](../../01-model-apis/README.md), above all the lesson about [tool calls](../../01-model-apis/02-intermediate/02-tool-calls.md).
- [`02-evaluation`](../../02-evaluation/README.md), levels 00 to 02.
- **Python 3.11 or newer.** The MCP library of level 02 needs it. Check with `python3 --version`.
- `models/requirements.txt` installed again in your virtual environment, because it now has the MCP library:

  ```bash
  pip install -r models/requirements.txt
  ```

## Estimated time

20–30 minutes.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Tool call check](01-tool-call-check.md) | 20 min |

The exercise, with its solution, is in [exercises/](exercises/README.md).
