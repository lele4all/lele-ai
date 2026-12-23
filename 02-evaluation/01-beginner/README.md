# 01 — Beginner

Turn "the answers look fine" into a score that you can repeat: questions with known good answers, rules that grade them, and a baseline
that shows how much the score moves on its own.

## Learning objectives

By the end of this level you will be able to:

- Build a small golden dataset with easy, difficult, and unanswerable questions.
- Grade free text with rules, and find the answers that the rules grade wrongly.
- Record a baseline over several runs, and compare two versions of a prompt.
- Explain when a difference is probably luck.

## Expected outcome

You can say "the new prompt is right in 74% of the answers, the old one in 43%, and luck alone rarely explains that", and show the
answers behind the numbers.

## Prerequisites

- [00 — Prerequisites](../00-prerequisites/README.md).
- The model server running, and the profile and the virtual environment loaded.

## Estimated time

3–4 hours. Part of it is waiting: one full evaluation takes about 5 minutes.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [A golden dataset](01-golden-dataset.md) | 45 min |
| 2 | [Checks with rules](02-rule-based-checks.md) | 45 min |
| 3 | [A baseline over repeated runs](03-baseline.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

The outputs come from `qwen3.5:2b-q4_K_M` on Ollama 0.40.25. **Your scores will be different.** Look for the same pattern.
