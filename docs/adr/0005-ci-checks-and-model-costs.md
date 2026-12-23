---
status: accepted
date: 2026-12-22
decision-makers: LeLe maintainer
---

# 0005 — CI checks and model costs

## Context and Problem Statement

Model answers vary and are slow without a GPU, but pull requests need checks that are fast and repeatable. Pull requests
from forks also cannot use secrets.

## Considered Options

1. Pull requests use a fake model and recorded responses; a scheduled job uses the real local model.
2. Every pull request calls the local model.
3. CI calls a hosted provider with a key.

## Decision Outcome

Chosen option: **1**.

| When | What runs | Blocks a merge |
| --- | --- | --- |
| Pull requests and `main` | `docs-quality`; `models`: ShellCheck and the tests of the grading rules; `lesson-code`: tests of the lesson code with a fake server | Yes |
| Weekly, on demand, and when its scripts change | `lesson-examples`: every lesson example with the default local model, on a GitHub-hosted runner | No |
| On demand, and when the check changes | `model-check`: the 40 tasks for each candidate model, on a GitHub-hosted runner | No |

- **CI never calls a paid API and holds no provider key.**
- Standard runners are [free for public repositories, with 4 CPUs, 16 GB of memory, and 14 GB of disk](https://docs.github.com/en/actions/reference/runners/github-hosted-runners).
- Each report records the model's digest, because a tag can point to a new version.
- A lesson that can use a hosted provider shows the expected cost and tells learners to set a spending limit first.
- The Ollama version, model tags, and prices are reviewed every quarter.

**Update, 2026-12-23:** the weekly `lesson-examples` run also applies the score thresholds of
[`02-evaluation`](../../02-evaluation/02-intermediate/03-score-thresholds-in-ci.md), as [ADR-0002](0002-definition-of-levels-complete.md)
requires. When the weekly run fails, it opens an issue or comments on the open one. It still does not block a merge.
`lesson-code` starts the PostgreSQL container of [`03-retrieval`](../../03-retrieval/README.md), so the search tests use a real database.

### Consequences

- Good, because pull requests are repeatable and work from forks.
- Bad, because a drop in model quality shows up in the scheduled run, not in the pull request that caused it.
