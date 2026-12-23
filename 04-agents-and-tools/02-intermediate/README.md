# 02 — Intermediate

The agent works. Now connect it to tools that live in another program, attack it with a text that it reads, and put a person before each action
that matters.

## Learning objectives

By the end of this level you will be able to:

- Serve tools over the Model Context Protocol (MCP), and use them in your own agent.
- Explain why a prompt does not stop prompt injection, and what does.
- Let a model propose an action, and let only a person execute it.

## Expected outcome

You can show a hostile text that persuades the model, and prove that nothing bad happens anyway.

## Prerequisites

- [01 — Beginner](../01-beginner/README.md), with the server running and the profile and the virtual environment loaded.
- Python 3.11 or newer.

## Estimated time

5–6 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [A local MCP server](01-mcp-server.md) | 60 min |
| 2 | [An MCP client](02-mcp-client.md) | 60 min |
| 3 | [Prompt injection and least privilege](03-prompt-injection.md) | 75 min |
| 4 | [Human approval before an action](04-human-approval.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

## Challenge

[Order helper](challenges/order-helper/README.md): add a tool to an agent, then prove that a hostile document cannot make the agent misuse it. The
[reference solution](solutions/order-helper/README.md) is there for afterwards.

## Guided project

[The LeLe Shop assistant](guided-project/README.md): one service that uses the four topics so far. It answers from the catalog and the policies, and drafts
tickets that a person approves. About 6 hours, in five steps.
