# 04 — Agents and tools

Let a model act through tools, keep it inside limits you set, and make sure that a hostile text cannot use it against you.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Confirm that your local model can request a tool | 20–30 min |
| [01 — Beginner](01-beginner/README.md) | Write an agent loop by hand, with clear tools and hard limits | 3–4 h |
| [02 — Intermediate](02-intermediate/README.md) | Serve and use tools over the Model Context Protocol (MCP), resist prompt injection, and ask a person before acting | 5–6 h, plus the challenge and the guided project |
| [Interview preparation](interview/README.md) | Explain how you would limit and review what an agent does | 1–2 h |

The guided project of level 02 is the [LeLe Shop assistant](02-intermediate/guided-project/README.md), about 6 hours. Level `03-advanced` (agent frameworks
compared, remote MCP servers with authorization) is planned after the first milestone.

## The idea

An **agent** is a loop. The model asks for a tool, your code runs it and returns the result, and the model decides what comes next, until it
answers or your code stops it:

```mermaid
flowchart LR
    Q[Question] --> M[Model]
    M -->|asks for a tool| G{Your code:<br/>is it allowed?<br/>is there a limit?}
    G -->|runs it| T[Tool]
    T -->|result or error| M
    M -->|no more tools| A[Answer]
    G -->|limit reached| S[Stop]
```

The model chooses the path. Your code decides what is possible. Every lesson of this topic moves one decision from the model to the code.

## The example

An assistant of the LeLe Shop that reads products, orders, and reviews. All the lessons use the code in one folder, [`examples/`](examples).

| File | What it does | Lesson |
| --- | --- | --- |
| `shop.py`, `shop_tools.py` | The data of the shop, and three tools that read it | 01, lesson 1 |
| `agent.py` | The loop, with its limits | 01, lessons 1 and 3 |
| `compare_tools.py` | The same tools with careless and with clear names and errors | 01, lesson 2 |
| `limits.py` | A tool that never helps | 01, lesson 3 |
| `catalog_server.py`, `mcp_client.py` | Tools in another program, over MCP | 02, lessons 1 and 2 |
| `injection.py` | Hostile reviews against a tool that acts | 02, lesson 3 |
| `approval.py` | A person decides before the action | 02, lesson 4 |

## How to work through this topic

1. Finish [`01-model-apis`](../01-model-apis/README.md) and [`02-evaluation`](../02-evaluation/README.md) first. The guided project will also need
   [`03-retrieval`](../03-retrieval/README.md), but these lessons do not.
2. Keep `models/start-ollama.sh` running in one terminal. In another, load the virtual environment and `source models/ollama.sh`.
3. Run the commands from the folder `04-agents-and-tools/examples`, unless a lesson says otherwise.
4. Finish level 02 with the [order helper challenge](02-intermediate/challenges/order-helper/README.md) and the
   [guided project](02-intermediate/guided-project/README.md), then answer the [interview questions](interview/README.md) out loud.

The outputs are real, including the mistakes, and come from `qwen3.5:2b-q4_K_M` on Ollama 0.40.25. An agent makes several calls, and each one
depends on the one before, so your results can differ more than in the other topics.

## Tests

| Command | Needs | Checks |
| --- | --- | --- |
| `python -m unittest discover 04-agents-and-tools/tests` | The Python packages | The lesson code, with a script in place of the model. Runs on every pull request |
| The tests of the [guided project](02-intermediate/guided-project/steps/05-measure-and-test.md) | Its containers | The assistant, without a model. Runs when the project changes |
| `04-agents-and-tools/tests/run-examples.sh` | The models, Docker, and about 10 minutes | Every example, the challenge solution, and the golden questions of the guided project. Runs weekly on GitHub |
