# Exercises — 02 Intermediate

One exercise per lesson. Load both profiles and the virtual environment first, work in `03-retrieval/examples` with the documents stored by
section, and try each one before you open the solution.

## Exercise 1 — Measuring retrieval

Lesson: [Measuring retrieval](../01-measuring-retrieval.md)

1. Change `LIMIT` in `measure.py` to 1, and then to 5. How does recall change for the search by meaning? Which value would you use?
2. In `embed_question`, send the question without the instruction. Measure again with 3 chunks.
3. In `chunks.py`, change `size` to 300, store the documents by size, and measure. The result is better than by section in some
   cases. Is it a fair comparison?

<details>
<summary>Solution</summary>

- **1.** Search by meaning:

  | Chunks | Recall | Missed |
  | --- | --- | --- |
  | 1 | 75% | `other-05`, and 5 of the 8 codes |
  | 3 | 92% | `other-05`, `code-04` |
  | 5 | 100% | None |

  Five chunks find everything, and the model has to read more text for every question. Three is a reasonable start. The final decision needs
  the measurement of lesson 3, because more chunks can also produce more wrong answers.
- **2.** Recall falls from 92% to 88%: `code-03` is missed too. In first place it falls from 75% to 62%. Nothing reported an error. Undo the
  change.
- **3.** With 300 characters, recall is 96%, above the 92% by section. But three chunks of 300 characters are much more text than three
  sections of about 120, so the search has more chances to include the evidence. Compare the same **amount of text**, for example three
  chunks of 300 with seven sections. With 5 sections, recall is already 100%.

</details>

## Exercise 2 — Keyword plus vector search

Lesson: [Keyword plus vector search](../02-keyword-plus-vector-search.md)

The search by words pushes good results down. Give the search by meaning more weight.

1. In `hybrid_search`, pass the list of the search by meaning **twice** to `merge`. Before you measure, guess what happens to
   `other_words` and to `code`.
2. Measure. Is it better than the original hybrid search?
3. You tried several weights, and one is the best with these 24 questions. What do you do before you use it?

<details>
<summary>Solution</summary>

- **1.** Its positions count double, so `other_words` should get better, and `code` can get worse.
- **2.** Recall stays at 96%, and MRR goes from 0.80 to 0.85:

  ```python
  def hybrid_search(connection, question, vector, limit, candidates=10):
      by_meaning = vector_search(connection, question, vector, candidates)
      by_words = keyword_search(connection, question, vector, candidates)
      return merge([by_meaning, by_meaning, by_words], limit)
  ```

  The questions with other words went up. The evidence for `SHP-017` went down from second place to third. It is a better average, and the
  same exchange as before with another price.
- **3.** Test it with new questions. You chose the weight because it was good with these ones, so their result says little. The
  challenge has 18 questions that no lesson uses.

</details>

## Exercise 3 — Refusing without evidence

Lesson: [Refusing without evidence](../03-refusing-without-evidence.md)

1. Without a model, test `source_of` with the chunk of the express shipping and these quotes: `Express shipping takes 2 business days`,
   `express shipping takes 2 BUSINESS days!`, `Express shipping takes 3 business days`, and `9.90`. Which ones should pass?
2. Your team wants fewer refusals, and suggests accepting a quote if 80% of its words are in the chunk. Which of the four quotes shows the
   danger?
3. The search did not find the policy for `other-05`, and the model answered from another one. Name two repairs, and say where each one acts.

<details>
<summary>Solution</summary>

- **1.** Save this in `examples/` and run it:

  ```python
  from chunks import split_all
  from evidence import source_of

  chunk = next(c for c in split_all("section") if c.id == "shipping#express-shipping")
  chunk.content = chunk.text
  for quote in (
      "Express shipping takes 2 business days",
      "express shipping takes 2 BUSINESS days!",
      "Express shipping takes 3 business days",
      "9.90",
  ):
      print(source_of(quote, [chunk]), "<-", quote)
  ```

  ```text
  shipping#express-shipping <- Express shipping takes 2 business days
  shipping#express-shipping <- express shipping takes 2 BUSINESS days!
  None <- Express shipping takes 3 business days
  None <- 9.90
  ```

- **2.** The third. Five of its six words are in the chunk, 83%, and the only wrong one is the number that the customer needs. Numbers, "not", and
  "only" are single words that change everything.
- **3.** For example:
  - **The search:** send five chunks instead of three. The search by meaning has the right one in fourth place. Measure how the other answers
    change.
  - **After the answer:** ask a judge if the quote answers the question. It is one more call, and you must test the judge first, as in
    [`02-evaluation`](../../../02-evaluation/02-intermediate/01-models-as-judges.md).

  A new prompt is the tempting repair, and the weakest one: the right text was never in the message.

</details>
