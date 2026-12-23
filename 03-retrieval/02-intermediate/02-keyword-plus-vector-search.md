# Keyword plus vector search

A search by meaning did not find `SHP-017`, and any text editor could. A search by words finds it at once, and finds nothing for "cash back".
Each one is good where the other is bad, so use both, and check that the result is really better.

## Learning objectives

- Say which questions each kind of search loses, and why.
- Merge two lists of results by position, and measure what you won and lost.

## Explanation

```bash
cd 03-retrieval/examples
python search.py "What does SHP-017 mean?"
```

```text
0.544  error-codes#error-shp-070
       Checkout error codes: Error SHP-070 The street number is missing. Add it, or write "no number".
0.536  error-codes#error-shp-107
       Checkout error codes: Error SHP-107 Express shipping is not available for this address. Choose standard shippi
0.520  error-codes#error-shp-071
       Checkout error codes: Error SHP-071 The postal code does not match the city. Correct one of them.
```

For the embedding model, all four codes mean almost the same thing: "an error code about shipping". That is a good summary of the meaning, and
the wrong answer for the customer. The same happens with product numbers, names of people, and versions.

PostgreSQL can also search by words, without pgvector:

- `to_tsvector` turns a text into its important words, in a basic form: "refunds" becomes `refund`, and "the" disappears.
- `plainto_tsquery` does the same with the question. It requires **all** the words, so [`search.py`](../examples/search.py) changes "and"
  to "or". One shared word is enough, and more shared words give a better position.

### Merging two lists

The scores cannot be added: 0.54 is a similarity, and 0.04 is a rank by words, with another scale. **Reciprocal rank fusion** uses only the
positions. In each list, a chunk earns `1 / (60 + position)`:

| Chunk | By meaning | By words | Total |
| --- | --- | --- | --- |
| `error-shp-070` | 1st: 1/61 | 2nd: 1/62 | 0.0325 |
| `error-shp-017` | 4th: 1/64 | 1st: 1/61 | 0.0320 |

`search.py` merges the first 10 of each list, so the right chunk goes from 4th place to 2nd. A chunk that is good in both lists goes up. The number 60 comes from the original paper, and is a common default.

## Example

```bash
python measure.py
```

```text
vector   recall@3 92%  MRR 0.81  (same_words 100%, other_words 88%, code 88%)
         missed: other-05, code-04
keyword  recall@3 71%  MRR 0.69  (same_words 100%, other_words 12%, code 100%)
         missed: other-01, other-02, other-03, other-04, other-05, other-07, other-08
hybrid   recall@3 96%  MRR 0.80  (same_words 100%, other_words 88%, code 100%)
         missed: other-05
```

| Search | Good at | Bad at |
| --- | --- | --- |
| By words | Codes: 100% | Other words: 12% |
| By meaning | Other words: 88% | Codes: 88%, and rarely in first place |
| Both | 96% in total | See below |

### The part that got worse

Recall went up from 92% to 96%, which is **one** question. MRR did not go up. For questions with other words, the search by words returns weak
results that share one unimportant word, and they push the right chunk down:

| Evidence in first place | By meaning | Both |
| --- | --- | --- |
| `other_words` (8) | 7 | 3 |
| `code` (8) | 3 | 6 |

So "hybrid search is better" is not a law. Here it exchanges one kind of question for the other. With three chunks in the message that is a
good exchange. With only one chunk, the search by meaning wins, 75% against 67%.

Measure with **your** documents. If your customers never write codes, the simpler search may be enough. In the
[challenge](challenges/policy-search/README.md) you look for a way to win on both sides.

## Common mistakes

- **Adding the two scores.** The scale with larger numbers decides everything.
- **Adding hybrid search because an article says so.** It is one more query, one more index, and one more thing to explain.
- **The wrong language.** `to_tsvector('english', ...)` treats Portuguese words badly. The configuration must match the documents.
- **Building the query with text from the user.** Pass it as a parameter, as `search.py` does.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--keyword-plus-vector-search).

## Further reading

- [PostgreSQL: full text search](https://www.postgresql.org/docs/18/textsearch.html)
- [Reciprocal rank fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf), the paper from 2009
