# Score thresholds in CI

An evaluation that you must remember to run and read will be forgotten. A threshold turns it into an automatic check: below this score,
stop.

## Learning objectives

- Choose thresholds from measured results, not from wishes.
- Decide which checks block a change and which ones run on a schedule.

## Explanation

[`gate.py`](../examples/gate.py) reads a results file and the rules in [`thresholds.json`](../examples/thresholds.json):

```json
{
  "minimum": {"all": 0.55, "fact": 0.75, "unknown": 0.35},
  "must_pass": ["fact-01"]
}
```

| Rule | Why |
| --- | --- |
| `all` | The whole evaluation did not fall |
| `fact`, `unknown` | One kind cannot fall while another hides it |
| `must_pass` | Questions too important for an average. One wrong answer is enough to stop |

### Where the numbers come from

These are the scores of four single runs of `v2`:

| | Run 1 | Run 2 | Run 3 | A later run | Lowest | Threshold |
| --- | --- | --- | --- | --- | --- | --- |
| all | 79% | 67% | 75% | 71% | 67% | 55% |
| fact | 100% | 100% | 100% | 88% | 88% | 75% |
| unknown | 75% | 62% | 88% | 50% | 50% | 35% |

The threshold is **a little below the lowest normal run**. The scheduled job runs each question once, so it has the noise of one run:

- **At the average**, the check would fail about half of the time with nothing broken. People then learn to ignore it.
- **Far below**, it would never fail, not even with a broken prompt.

Test the threshold with a version that you know is worse. If it passes, the threshold is too low.

### Which questions must always pass

The first version of this file also had `fact-03`, "How much does express shipping cost?", in `must_pass`. It passed in the first three runs of the
table. Later, a run on GitHub stopped because of this answer:

```text
Express shipping always costs 9.90 for orders within Brazil and Portugal only. I don't know. Please ask our support team.
```

The price is right, but the answer also says that it does not know, so the check is right to refuse it. We then asked both questions 40 times:

| Question | Failed |
| --- | --- |
| `fact-01` | 0 of 40 |
| `fact-03` | 2 of 40 |

A rule that says "always" for a question that passes 95% of the time stops the job with nothing broken. `fact-03` left the list, and it still counts in
`fact`, which has a minimum. When the assistant is repaired, it can come back. A few good runs do not show that a question always passes, and
0 of 40 is also not a proof.

### Not a goal

A threshold is not a goal. 55% is not a good score for a shop. It says "not worse than today", and you raise it when the assistant
improves.

## Example

```bash
cd 02-evaluation/examples
python gate.py results/v1.json
python gate.py results/v2.json
```

```text
FAIL
all: 43% is below 55%
unknown: 0% is below 35%
```

```text
PASS
```

The first command also ends with exit code `1`. That is all a CI system needs: a step that returns an error stops the job.

### What runs when

This repository does it like this ([ADR-0005](../../docs/adr/0005-ci-checks-and-model-costs.md)):

```mermaid
flowchart LR
    A[Pull request] --> B[Tests with fakes and recordings: seconds]
    B -->|fail| C[Merge blocked]
    D[Every week, or on demand] --> E[Evaluation with the real model: minutes]
    E --> F{Below a threshold?}
    F -->|yes| G[An issue is opened]
    F -->|no| H[Nothing to do]
```

| | On every pull request | On a schedule |
| --- | --- | --- |
| Time | Seconds | Minutes |
| Same result every time | Yes | No |
| A failure | Blocks the merge | Opens an issue, and a person reads the answers |

A check that varies should not block everybody's work. The price is a delay: a prompt that makes answers worse can be merged on Tuesday
and noticed on Monday. So run the evaluation by hand **before** you merge a change to a prompt, a model, or the policies.

The scheduled run also finds what no pull request shows: a new version of the model behind the same name.

## Common mistakes

- **Lowering the threshold to make the job green.** If you lower it, write down why.
- **Running a failed evaluation again until it passes.** Read the answers first. Two failures in a row are rarely luck.
- **Only one total score.** An improvement in one kind can hide a fall in another.
- **Calling a paid model on every push.** Know the cost of one evaluation, and multiply it by the number of runs.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--score-thresholds-in-ci).

## Further reading

- [GitHub Actions: events that trigger workflows](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows)
