# 05 — AI-assisted engineering

Work with a coding agent the way you would with a new colleague: clear instructions, small tasks, and careful review.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Choose a coding agent, and know what it can access and cost | 40–50 min |
| [01 — Beginner](01-beginner/README.md) | Write project instructions, and describe a task an agent can finish | 2–3 h |
| [02 — Intermediate](02-intermediate/README.md) | Review a change written by an agent, and verify it with tests | 3–4 h, plus the challenge |
| [Interview preparation](interview/README.md) | Explain where you use AI at work, and where you do not | 1–2 h |

Level `03-advanced` (team policies and measuring the effect) is planned after the first milestone.

## The idea

The agent makes the code cheap. Knowing if it is the right code is still your work, and it starts before the first line:

```mermaid
flowchart LR
    R[Request] --> T[Task:<br/>rules and criteria]
    T --> A[Agent,<br/>in a sandbox]
    I[AGENTS.md] --> A
    A --> C[Change]
    C --> V{Your review<br/>and tests from<br/>the request}
    V -->|a defect| T
    V -->|right| M[Merge]
```

You write the criteria, not the author of the code. That is the idea of every lesson here.

**You need no coding agent and no account.** Lesson 2 of level 01 uses the local model to write one function. The changes to review are in the folder.

## The example

Small rules of the LeLe Shop: coupons, shipping, and points. All the lessons use the code in one folder, [`examples/`](examples).

| File | What it does | Lesson |
| --- | --- | --- |
| `access.py`, `sandbox.py` | What a program can reach, and a container that has nothing to steal | 00, lesson 1 |
| `check_agents_file.py`, `agents-file/` | Finds what is not true any more in an `AGENTS.md` | 01, lesson 1 |
| `compare_tasks.py`, `acceptance.py`, `tasks/` | A vague and a clear task for the same model, with criteria as code | 01, lesson 2 |
| `review/` | A request, and a change that does something else | 02, lesson 1 |
| `mutate.py`, `coupons/` | Breaks the code to test the tests | 02, lesson 2 |

An AI assistant wrote the changes with defects in `review/` and in the challenge, on purpose.
The file in the exercises of level 02 is a real attempt of the local model.

## How to work through this topic

1. Finish [`04-agents-and-tools`](../04-agents-and-tools/README.md) first. The other topics help, but are not necessary.
2. Load the virtual environment. For `compare_tasks.py`, also keep `models/start-ollama.sh` running and `source models/ollama.sh`.
3. Run the commands from the folder `05-ai-assisted-engineering/examples`, unless a lesson says otherwise.
4. Finish with the [loyalty points challenge](02-intermediate/challenges/loyalty-points/README.md), then answer the
   [interview questions](interview/README.md) out loud.

The outputs are real. Only those of `compare_tasks.py` change between computers. They come from `qwen3.5:2b-q4_K_M` on Ollama 0.40.25.

## Tests

| Command | Needs | Checks |
| --- | --- | --- |
| `python -m unittest discover 05-ai-assisted-engineering/tests` | The Python packages and Docker | The lesson code, the challenge, and the `AGENTS.md` of this repository, without a model. Runs on every pull request |
| `05-ai-assisted-engineering/tests/run-examples.sh` | The model, Docker, and about 5 minutes | Every example. Runs weekly on GitHub |
