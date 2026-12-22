---
status: accepted
date: 2026-12-22
decision-makers: LeLe maintainer
---

# 0002 — Definition of "levels 00–02 complete"

## Context and Problem Statement

`lele-ai` holds a content slot under the work-in-progress limit until levels `00`–`02` are complete in every topic that
plans them ([lele-playground ADR-0011](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0011-repository-creation-and-work-in-progress-limit.md)).
That point also closes the first milestone, so it needs a testable definition.

## Decision Outcome

Levels `00`–`02` are complete when **all five topics have them published**, and:

- Each level has a `README.md` with learning objectives, expected outcomes, and estimated time.
- Each lesson has an explanation, a runnable example, and an exercise with a solution.
- Every example was run by the author against the default local model on Linux or WSL2, with no account.
- Each topic has a challenge and an `interview/` folder.
- The guided project in `04-agents-and-tools/02-intermediate/` runs from a clean clone and passes its tests in CI.
- The weekly model run meets the score threshold set when `02-evaluation` is written.
- The pull request workflows are green on `main`, with no provider key in CI.

### Consequences

- Good, because the milestone is checked against a list, not judged.
- Good, because it frees the content slot for the next repository at a clear point.
