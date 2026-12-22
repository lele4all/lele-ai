# 02 — Evaluation

Replace "it looks better" with a number. This topic comes second so that every later lesson can measure its result.

## Levels

The lessons are not written yet. This outline lists what each level will contain
([ADR-0011](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0011-repository-creation-and-work-in-progress-limit.md)).

| Level | You will be able to |
| --- | --- |
| 00 — Prerequisites | Run and read a Python test |
| 01 — Beginner | Build a small dataset, grade answers with rules, and record a baseline |
| 02 — Intermediate | Use a model as a judge with care, test your code without a model, and stop a change that lowers the score |
| Interview preparation | Explain how you would measure an AI feature before and after release |

Level `03-advanced` (tracing and evaluation in production) is planned after the first milestone.

## Planned lessons

### 00 — Prerequisites

1. Python testing check: one test, one failure, one fix.

### 01 — Beginner

1. A golden dataset: questions with known good answers.
2. Rule-based checks: exact, partial, and structural.
3. A baseline over repeated runs.

### 02 — Intermediate

1. Models as judges, and where they fail.
2. Tests without a model: fakes and recorded responses.
3. Score thresholds in CI.

Challenge: find out which of two prompts is better, and show that the difference is not luck.
