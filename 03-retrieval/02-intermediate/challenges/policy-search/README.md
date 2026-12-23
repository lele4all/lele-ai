# Challenge — Policy search

The LeLe Shop has a search that compares words. It is excellent for error codes, and useless for a customer who writes "I dropped my flask"
when the policy says "bottle".

**Make the search find answers that use different words from the question, without lowering its score elsewhere.**

## What you have

- [`start.py`](start.py): the search of today.
- [`check.py`](check.py): the grade. It uses 18 questions that are not in the lessons, 6 of each kind.
- Everything in [`examples/`](../../../examples), with the documents stored by `python store.py section`.

## Requirements

1. Write one Python file with the function `search(connection, question, limit)`. It returns the ids of the best chunks, best first.
2. Develop with [`questions.jsonl`](../../../examples/questions.jsonl) and `measure.py`. Use `check.py` only when you think that you are ready:
   the first result is worth more than the tenth.
3. Do not put questions, answers, or chunk ids in the code.
4. Report recall and MRR by kind, before and after, with the 24 questions of the lessons.

## Acceptance criteria

- [ ] `python 03-retrieval/02-intermediate/challenges/policy-search/check.py your_search.py` prints `PASS`. Among the first three chunks, it
      needs 6 of 6 for `same_words`, 5 of 6 for `other_words`, and 6 of 6 for `code`.
- [ ] A question with a code has the right chunk in **first** place in the questions of the lessons.
- [ ] A question without a code is not worse than with the search by meaning alone.
- [ ] You can say what your search costs: calls to a model, queries, and what must change when the shop invents a new kind of code.

## Hints

- Run `check.py start.py` first, to see what is missing.
- Try the search by meaning alone. It also fails, for another reason.
- Two lists do not have to be merged in the same way for every question.

## After you finish

Compare with the [reference solution](../../solutions/policy-search/README.md). Then prepare to explain in an interview why you did not
simply use the search with the best average.
