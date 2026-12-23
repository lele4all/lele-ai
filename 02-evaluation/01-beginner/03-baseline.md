# A baseline over repeated runs

A score means little alone. It becomes useful next to another score: the **baseline**, the result of the version you have today. First
learn how much that number moves when nothing changes.

## Learning objectives

- Record a baseline with several runs of each question.
- Compare two versions case by case, and estimate how easily luck explains the difference.

## Explanation

The model chooses among likely words, so the same question can be right in one run and wrong in the next. This is why the evaluation asks
each question more than once. This is the start of the report for `v1`:

```bash
cd 02-evaluation/examples
python run_eval.py --prompt v1 --runs 3 --output results/v1.json
```

```text
prompt v1, model qwen3.5:2b-q4_K_M
score: 43% (31 of 72)
  fact: 100%
  yes_no: 29%
  unknown: 0%
by run: 46%, 38%, 46%
```

Read it from the bottom:

- **By run:** the same prompt got 38% and 46%. A later run of the same version got 54%. So a change of a few points in one run says
  nothing.
- **By kind:** the total hides the real problem. The assistant finds every fact, and **never** admits that it does not know.
- **The total:** it is good for comparing versions, and bad for understanding them.

The report by kind says what to change. The prompt `v1` never mentions unanswerable questions, so [`v2`](../examples/prompts/v2.txt)
does:

```text
You are the assistant of the LeLe Shop. Answer the customer's question in one short sentence, using only the policies below.
If the policies do not answer the question, reply exactly: I don't know. Please ask our support team.
For a yes or no question, start with Yes or No.
```

```bash
python run_eval.py --prompt v2 --runs 3 --output results/v2.json
```

```text
prompt v2, model qwen3.5:2b-q4_K_M
score: 74% (53 of 72)
  fact: 100%
  yes_no: 46%
  unknown: 75%
by run: 79%, 67%, 75%
```

## Example

[`compare.py`](../examples/compare.py) puts the two results side by side, case by case:

```bash
python compare.py results/v1.json results/v2.json
```

```text
A: 43%   B: 74%   difference: +31 points
B is better in 13 cases: unknown-01, unknown-02, unknown-03, unknown-04, unknown-05, unknown-06, unknown-07, unknown-08, yes_no-01, yes_no-03, yes_no-05, yes_no-07, yes_no-08
B is worse in 1 cases: yes_no-04
luck alone gives a difference this large in 0.6% of the shuffles
```

### Better on average, worse in one case

`v2` fails `yes_no-04`, which `v1` answered correctly. The question is "Do you ship to Spain?", and `v2` said "I don't know. Please ask
our support team." The new instruction made the assistant too careful. A case that was right and is now wrong is a **regression**, and
the average hides it. Always read this list.

### What the last line means

Suppose that the two prompts were equally good. Then, for each question, "B better" and "A better" would be equally likely, like the two
sides of a coin. The program flips that coin for every question, 10,000 times, and counts how often the difference is at least as large
as the real one. This is a **permutation test**.

| Result | How to read it |
| --- | --- |
| 0.6% | Luck rarely does this. The difference is probably real |
| 22% | Luck does this often. You do not know yet |

Many teams use 5% as the limit. It is a convention, not a law, and the number does not say how **large** or how **useful** the
improvement is.

The second line of the table is also real. Another evaluation of the same two prompts, with **one** run of each, gave 54% and 71%, and
luck explained that difference in 22.3% of the shuffles. With one run you could have thrown away a prompt that helps.

### More runs or more questions?

| | It tells you |
| --- | --- |
| More runs of the same question | How stable the answer to this question is |
| More questions | How the assistant does with questions you did not think of |

Three runs of 24 questions are not 72 independent tests, so `compare.py` counts each question once, with its share of correct answers.
If you have time for more calls, add questions first.

## Common mistakes

- **Celebrating one good run.** Run the old version again too.
- **Changing the prompt and the model together.** You will not know which one helped.
- **Looking only at the average.** Read the results by kind, and the regressions.
- **Trying twenty prompts on the same questions and keeping the best.** One of them wins by luck. Keep some questions apart, and use them
  only at the end.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--a-baseline-over-repeated-runs).

## Further reading

- [Permutation test](https://en.wikipedia.org/wiki/Permutation_test)
