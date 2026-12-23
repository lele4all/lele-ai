# Refusing without evidence

A search always returns something. For a question that the documents do not answer, it returns the closest wrong texts, and the model is
tempted to use them. A good assistant must notice it and say "I don't know".

## Learning objectives

- Show with numbers why a similarity limit is not enough.
- Ask for a quote, and check in code that the quote is in the source.
- Measure the complete path, and say which part caused each mistake.

## Explanation

### First idea: a similarity limit

"If the best chunk is below 0.6, refuse." These are the best similarities for some questions:

| Similarity | Question | Do the documents answer it? |
| --- | --- | --- |
| 0.68 | How heavy is the water bottle? | **No** |
| 0.64 | Do you have a store in Lisbon? | **No** |
| 0.62 | Is the hoodie made of organic cotton? | **No** |
| 0.55 | I was out when the driver came. What happens to my parcel? | Yes |
| 0.52 | Will the decals survive the rain? | Yes |

The order is almost the opposite of what you need. The documents say a lot about the bottle, and not its weight. No limit separates the two
groups:

| Limit | Answerable questions refused (of 24) | Unanswerable questions accepted (of 8) |
| --- | --- | --- |
| 0.50 | 0 | 5 |
| 0.60 | 7 | 3 |
| 0.70 | 16 | 0 |

Similarity says "this is the subject". It does not say "this is the answer". A low limit can still save a call to the model for questions that
have nothing to do with the shop.

### Second idea: a quote that the code can check

[`evidence.py`](../examples/evidence.py) asks the model for two things, with a schema:

```json
{"quote": "the sentence of the source that proves the answer, or null", "answer": "one short sentence, or null"}
```

Then the code looks for the quote in the chunks that it sent:

| The model returns | The code does |
| --- | --- |
| No quote | Refuses |
| A quote that is in no chunk | Refuses. The proof is invented |
| A quote of one or two words | Refuses. "Brazil" proves nothing |
| A quote that is in a chunk | Shows the answer, with that chunk as its source |

The comparison ignores capital letters, punctuation, and line breaks, and nothing else. The source comes from the place where the quote was
**found**, so the model cannot cite the wrong one.

## Example

```bash
cd 03-retrieval/examples
python evidence.py "Is the hoodie made of organic cotton?"
```

```text
model:   { "quote": null, "answer": "The provided sources do not mention whether the LeLe hoodie is made of organic cotton." }
answer:  I don't know. Please ask our support team.
sources: none
```

Now measure both ways to answer, with the same chunks for the 32 questions. It takes about 5 minutes:

```bash
python measure_answers.py
```

```text
ask
  other-02  refused too much: I don't know. Please ask our support team.
  other-05  NOT FOUND, ANSWERED: You can still report the error within 14 days of delivery with a photo of the item and box [2].
  none-02   NOT REFUSED: No, we do not offer installment plans for this order. [1]
  none-08   NOT REFUSED: The provided sources do not contain information regarding the weight of the water bottle. [1]
  {'correct': 22, 'refused too much': 1, 'NOT FOUND, ANSWERED': 1, 'refused well': 6, 'NOT REFUSED': 2}

evidence
  other-05  NOT FOUND, ANSWERED: You can fix it by adding the correct street number or writing "no number".
  other-06  refused too much: I don't know. Please ask our support team.
  code-06   refused too much: I don't know. Please ask our support team.
  {'correct': 21, 'NOT FOUND, ANSWERED': 1, 'refused too much': 2, 'refused well': 8}
```

| | `ask` | `evidence` |
| --- | --- | --- |
| Unanswerable questions refused | 6 of 8 | 8 of 8 |
| Answerable questions answered correctly | 22 of 24 | 21 of 24 |

The quote stopped the invented answer about installments, and cost one good answer. The same measurement on a GitHub runner had the same
direction and a higher price:

| On another computer | `ask` | `evidence` |
| --- | --- | --- |
| Unanswerable questions refused | 7 of 8 | 8 of 8 |
| Answerable questions answered correctly | 22 of 24 | 19 of 24 |

So the quote refuses better and also refuses more good questions: here between one and three of 24. For a shop that can be a good exchange,
because a wrong promise costs more than "please ask our support team". With 32 questions, differences this small are not proof. Measure with more
questions before you decide.

### What a quote cannot do

Look at `other-05`: "I typed the wrong street. Is it too late to fix it?" The search did not find the right policy. The model then quoted a
**real** sentence, about an error code for a missing street number, and wrote an answer to another question. The code accepted it, because the
quote exists.

A quote proves that the text is in the source. It does not prove that it answers the question. The repair here is the **search**, and the label
`NOT FOUND, ANSWERED` says so. This is why you measure both parts:

| Label | What to repair |
| --- | --- |
| `NOT FOUND, ANSWERED`, `not found, refused` | The search: split, words, meaning, number of chunks |
| `WRONG`, `refused too much` | The prompt or the chat model |
| `NOT REFUSED` | The check of the evidence |

## Common mistakes

- **Trusting "answer only from the sources" in the prompt.** It helps, and one or two of the eight questions still got through.
- **Measuring only correct answers.** An assistant that never refuses then looks better than it is.
- **Refusing without a next step.** Send the customer to a person.
- **Accepting a quote that is "almost" there.** If you relax the comparison, test it with invented quotes too.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--refusing-without-evidence).

## Further reading

- [Models as judges](../../02-evaluation/02-intermediate/01-models-as-judges.md), another way to check if a source supports an answer
