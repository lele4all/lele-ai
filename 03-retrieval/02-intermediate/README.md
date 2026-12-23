# 02 — Intermediate

A demonstration with three good questions convinces everybody. This level finds out what happens with the others: is the right text found, does
the answer use it, and does the assistant stay silent when the documents do not say?

## Learning objectives

By the end of this level you will be able to:

- Measure the search alone, with recall and MRR, and say which part of the system failed.
- Combine a search by words with a search by meaning, and show for which questions it helps.
- Refuse to answer without evidence that the code can check.

## Expected outcome

You can show a table with the result of each search method for each kind of question, and explain which one you chose and what it costs.

## Prerequisites

- [01 — Beginner](../01-beginner/README.md), with the documents stored by `python store.py section`.
- [`02-evaluation`](../../02-evaluation/README.md): datasets, and results by kind.

## Estimated time

4–5 hours, plus 2–3 hours for the challenge.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Measuring retrieval](01-measuring-retrieval.md) | 60 min |
| 2 | [Keyword plus vector search](02-keyword-plus-vector-search.md) | 60 min |
| 3 | [Refusing without evidence](03-refusing-without-evidence.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

## Challenge

[Policy search](challenges/policy-search/README.md): make the shop's search find answers that use different words from the question, without
lowering its score elsewhere. The [reference solution](solutions/policy-search/README.md) is there for afterwards.
