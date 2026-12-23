# Reference solution — Policy search

Try the [challenge](../../challenges/policy-search/README.md) first. This is one solution, not the only one.

```bash
cd 03-retrieval/02-intermediate/challenges/policy-search
python check.py start.py
python check.py ../../solutions/policy-search/policy_search.py
```

The last lines of each:

```text
same_words 6 of 6 (needs 6), other_words 0 of 6 (needs 5), code 6 of 6 (needs 6)
FAIL
```

```text
other-4: expected warranty#what-is-not-covered, got damaged-items#what-the-shop-does, returns#items-that-cannot-be-returned, products#water-bottle-bot-750
same_words 6 of 6 (needs 6), other_words 5 of 6 (needs 5), code 6 of 6 (needs 6)
PASS
```

## The idea

The two kinds of question need different searches, and code can tell them apart: a shop code is three capital letters, a hyphen, and three
digits. So [`policy_search.py`](policy_search.py) does this:

1. If the question has a code, the chunks with that exact code come first.
2. The search by meaning fills the remaining places.

A question without a code gets exactly the search by meaning, so nothing gets worse there.

## Compared with the others

With the 24 questions of the lessons and three chunks:

| Search | Recall | MRR | Held-out check |
| --- | --- | --- | --- |
| By words (`start.py`) | 71% | 0.69 | FAIL: 0 of 6 with other words |
| By meaning | 92% | 0.81 | FAIL: 4 of 6 codes |
| Hybrid of the lesson | 96% | 0.80 | PASS |
| Reference solution | 96% | 0.96 | PASS |

The hybrid search passes too, and it is more general. The solution has the right chunk in first place more often, so you could send fewer
chunks to the model.

## What it costs

- **It knows the format of the codes.** When the shop invents `GIFT-12`, the rule does not see it, and nobody gets an error. Add a test
  question for every new kind of code.
- **One more query** for questions with a code. It reads all the chunks, which is fine for 53 and not for a million. A column with the
  codes of each chunk, and an index, would solve it.
- **It depends on the user writing the code well.** `pay 204` does not match.

## The failure that stays

"I dropped my flask and it is dented. Will you replace it for free?" expects "The warranty does not cover drops, scratches, or normal wear."
The search returned the policy for damaged items, which is close and has the **opposite** answer: a free replacement. This is a dangerous
mistake, because the model would have good evidence for the wrong answer.

Two repairs to try: write "drops" and "dents" in the warranty policy with the words that customers use, or let a second model order the first
ten chunks again (reranking, planned for level 03). Improving the document is the cheaper one, and it helps people too.

## Interview talking points

- I looked at the results by kind. The average hid that each search failed for a different group.
- A simple rule was better than a general method for this shop, and I can say when it stops working.
- The final check used questions that I had not used for development.
