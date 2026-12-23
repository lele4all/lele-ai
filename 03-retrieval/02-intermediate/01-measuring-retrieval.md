# Measuring retrieval

The assistant gave a wrong answer. Was the right text missing, or did the model ignore it? If you change the prompt when the search is the
problem, you waste a day. So measure the search **alone**, before any answer is written.

## Learning objectives

- Write questions whose correct result does not depend on how you split the documents.
- Read recall and MRR, and compare two ways to split.

## Explanation

[`questions.jsonl`](../examples/questions.jsonl) has 32 questions of four kinds:

| Kind | Example | What it tests |
| --- | --- | --- |
| `same_words` (8) | How many days does express shipping take? | The easy case |
| `other_words` (8) | Will the decals survive the rain? | Meaning |
| `code` (8) | What does PAY-204 mean? | Exact names that look alike |
| `unknown` (8) | How heavy is the water bottle? | Nothing to find. Lesson 3 uses them |

Each answerable question has its **evidence**: a short sentence copied from the document.

```json
{"id": "other-08", "kind": "other_words", "question": "Will the decals survive the rain?", "evidence": "They resist water and sunlight", "answer": ["resist|survive"]}
```

A result is right if one of the chunks contains the evidence. If the dataset named a chunk instead, you would have to write it again each time
you split the documents differently.

Two numbers describe the search:

| Measure | Question it answers |
| --- | --- |
| **Recall@3** | For how many questions is the evidence among the first 3 chunks? If it is not there, the model cannot answer |
| **MRR** (mean reciprocal rank) | How high is it? First place counts 1, second 1/2, third 1/3, and not found 0 |

Recall decides if a good answer is **possible**. A higher place makes it easier, and lets you send fewer chunks.

This measurement calls only the embedding model, so it takes a few seconds, and the result does not change from run to run.

## Example

Compare the two ways to split from the last level:

```bash
cd 03-retrieval/examples
python store.py size
python measure.py
python store.py section
python measure.py
```

These are the lines for the search by meaning:

```text
stored 45 chunks, split by size
vector   recall@3 83%  MRR 0.72  (same_words 100%, other_words 62%, code 88%)
         missed: other-03, other-05, other-08, code-01
...
stored 53 chunks, split by section
vector   recall@3 92%  MRR 0.81  (same_words 100%, other_words 88%, code 88%)
         missed: other-05, code-04
```

- The same model and the same documents gave a different result, only because of the split.
- `same_words` is 100% in both. If you had tested only easy questions, you would have seen no difference.
- 24 questions are few: one question is 4 points. Read **which** ones are missed, not only the total.

The two that are still missed are different problems:

| Missed | Question | What the documents say |
| --- | --- | --- |
| `other-05` | I typed the wrong street. Is it too late to fix it? | "The address and the items can be changed until the order is packed (...)" |
| `code-04` | What does SHP-017 mean? | The heading is "Error SHP-017" |

The second is surprising. The exact code is in the heading, and the search by meaning did not find it. The next lesson explains it.

## Common mistakes

- **Measuring only the final answer.** You see that something failed, and not what.
- **Raising the number of chunks until recall is 100%.** The model then has to find the answer among more text that does not matter.
- **Questions written with the document open.** You repeat its words without noticing. Real customers do not.
- **Comparing results from different documents or questions.**

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--measuring-retrieval).

## Further reading

- [Evaluation of ranked retrieval results](https://nlp.stanford.edu/IR-book/html/htmledition/evaluation-of-ranked-retrieval-results-1.html),
  from *Introduction to Information Retrieval*
