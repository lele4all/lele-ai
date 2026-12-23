# 02 — Intermediate

Rules cannot grade everything, and a full evaluation is too slow for every commit. This level adds a model as a judge, tests that need
no model, and a threshold that stops a change.

## Learning objectives

By the end of this level you will be able to:

- Decide when a model may grade answers, and measure how often it agrees with a person.
- Test the code around a model with fakes and recorded answers.
- Set score thresholds from measured results, and apply them in CI.

## Expected outcome

Your repository has fast tests on every change, a slower evaluation on a schedule, and a rule that says when a score is too low. You can
explain what each one catches and what it misses.

## Prerequisites

- [01 — Beginner](../01-beginner/README.md), with `results/v1.json` and `results/v2.json` from its last lesson.
- The model server running, and the profile and the virtual environment loaded.

## Estimated time

4–5 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Models as judges](01-models-as-judges.md) | 60 min |
| 2 | [Tests without a model](02-tests-without-a-model.md) | 45 min |
| 3 | [Score thresholds in CI](03-score-thresholds-in-ci.md) | 45 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

## Challenge

[Ticket prompts](challenges/ticket-prompts/README.md): find out which of two prompts is better, and show that the difference is not luck.
The [reference solution](solutions/ticket-prompts/README.md) is there for afterwards.
