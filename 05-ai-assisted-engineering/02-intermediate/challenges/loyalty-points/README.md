# Challenge — Loyalty points

An agent finished the loyalty points of the LeLe Shop. The code is short and clean, the description is friendly, and all the tests are green.
It has six defects.

**Review the pull request, and write a test for each defect.**

## What you have

- [`request.md`](request.md): what the shop asked for. It is right, also where you would decide differently.
- [`pull-request/`](pull-request): the [description](pull-request/description.md), the [code](pull-request/points.py), and
  [its tests](pull-request/test_points.py). An AI assistant wrote them for this challenge, with the defects on purpose.
- [`check.py`](check.py): the grade. It runs **your tests** against a right version, and against six versions with one defect each.

## Requirements

1. Write one file with `unittest` that imports from `points`, as the tests of the pull request do.
2. Your tests accept every version that follows `request.md`. Do not test texts of errors, because the request does not define them.
3. Write a review with one comment for each defect: the line, a call that shows it, and the sentence of the request.

## Acceptance criteria

- [ ] `python 05-ai-assisted-engineering/02-intermediate/challenges/loyalty-points/check.py your_tests.py` prints `defects found: 6 of 6` and `PASS`.
- [ ] Each of your comments has a call and its wrong result.
- [ ] You can say which defect costs the shop the most, and which one is a legal problem.
- [ ] You can say which sentences of the description are not true.

## Hints

- Start with the tests of the pull request in `check.py`. The result shows how much "all tests pass" says.
- Read the request one sentence at a time, and write the test before you look at the code.
- [`mutate.py`](../../../examples/mutate.py) with the code and the tests of the pull request points to two of the six. Why not to the others?

## After you finish

Compare with the [reference solution](../../solutions/loyalty-points/README.md).
