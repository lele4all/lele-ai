# 02 — Evaluation

Replace "it looks better" with a number. This topic comes second so that every later lesson can measure its result.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Run a Python test, read a failure, and fix it | 30–45 min |
| [01 — Beginner](01-beginner/README.md) | Build a small dataset, grade answers with rules, and record a baseline | 3–4 h |
| [02 — Intermediate](02-intermediate/README.md) | Use a model as a judge with care, test your code without a model, and stop a change that lowers the score | 4–5 h, plus the challenge |
| [Interview preparation](interview/README.md) | Explain how you would measure an AI feature before and after release | 1–2 h |

Level `03-advanced` (tracing and evaluation in production) is planned after the first milestone.

## The example

All the lessons evaluate one small feature: an assistant that answers customers from the [policies of the LeLe Shop](examples/policy.txt).
Because the lessons build on each other, their code is in one folder, [`examples/`](examples).

| File | What it does | Lesson |
| --- | --- | --- |
| `assistant.py`, `prompts/` | The feature, with two versions of its prompt | All |
| `dataset.jsonl` | 24 questions, each with the rule that a good answer follows | 01, lesson 1 |
| `checks.py` | The rules | 01, lesson 2 |
| `run_eval.py`, `compare.py` | Score one version, and compare two | 01, lesson 3 |
| `judge.py`, `judge_cases.jsonl` | A model as a judge, and 24 answers labelled by a person to test it | 02, lesson 1 |
| `replay.py`, `recordings.json` | Recorded answers for tests | 02, lesson 2 |
| `gate.py`, `thresholds.json` | Stop a change that lowers the score | 02, lesson 3 |

## How to work through this topic

1. Finish levels 00 and 01 of [`01-model-apis`](../01-model-apis/README.md) first.
2. Keep `models/start-ollama.sh` running in one terminal and work in another, with `source models/ollama.sh` and the virtual environment.
3. Run the commands from the folder `02-evaluation/examples`, unless a lesson says otherwise.
4. Finish level 02 with the [ticket prompts challenge](02-intermediate/challenges/ticket-prompts/README.md), then answer the
   [interview questions](interview/README.md) out loud.

The outputs are real, including the mistakes of the model. **Your scores will be different**, and
[one lesson](01-beginner/03-baseline.md) is about how different they can be.

## Tests

| Command | Needs | Checks |
| --- | --- | --- |
| `python -m unittest discover 02-evaluation/tests` | The Python packages | The lesson code, with fakes and recorded answers. Runs on every pull request |
| `02-evaluation/tests/run-examples.sh` | The model, and about 8 minutes | Every example, and the score thresholds. Runs weekly on GitHub |
