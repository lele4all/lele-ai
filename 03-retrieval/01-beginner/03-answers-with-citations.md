# Answers with citations

You can find the right chunk. Now let the model write the answer, and show the customer, or your colleague, where it came from. An answer
that nobody can check is only a claim.

## Learning objectives

- Send the chunks that you found, numbered, together with the question.
- Turn the numbers in the answer into real sources, and reject the ones that do not exist.

## Explanation

[`ask.py`](../examples/ask.py) sends three chunks in one message:

```text
Sources:

[1] Shipping: Nobody at home
The courier tries two times. After that, the package waits 10 days at the nearest post office, and then it goes back to the warehouse.

[2] ...

Question: I was out when the driver came. What happens to my parcel?
```

The instructions say three things: use only the sources, end with the number of the source, and say "I don't know" when the sources do not
answer.

The work is divided as in [structured output](../../01-model-apis/02-intermediate/01-structured-output.md): the model proposes, and the
code decides.

| Who | What |
| --- | --- |
| Model | Writes the sentence and a number, such as `[1]` |
| Code | Checks that source 1 exists, and replaces it with `shipping#nobody-at-home` |
| Code | Replaces an answer without a valid source with "I don't know. Please ask our support team." |

Never ask the model for a link or a file name. It can write one that looks right and does not exist. A number from 1 to 3 is easy to check.

## Example

```bash
cd 03-retrieval/examples
python ask.py "I was out when the driver came. What happens to my parcel?"
```

```text
found:   shipping#nobody-at-home, returns#items-that-cannot-be-returned, error-codes#error-shp-107
answer:  If you were out when the driver arrived, your package will wait 10 days at the nearest post office before being returned to the warehouse [1].
sources: shipping#nobody-at-home
```

The policy says "courier" and "package", and the customer said "driver" and "parcel". The search found it by meaning.

The answer is also **not complete**: the courier tries two times before the package goes to the post office. The source is there, so a reader
can see it.

### A citation is not a proof

```bash
python ask.py "Can I pay in three installments?"
```

```text
found:   error-codes#error-pay-214, damaged-items#who-pays-the-return-shipping, orders#gifts
answer:  No, we do not offer installment plans for this order. [1]
sources: error-codes#error-pay-214
```

The number is valid, and the source exists. But it says that the bank does not allow purchases in another country, and nothing about
installments. The answer is **invented**, and the citation makes it look serious.

The code checked that the source exists. It did not check that the source says it. The last lesson of level 02 adds that check.

## Common mistakes

- **Sending every chunk "to be safe".** It is slower, it can cost more, and it can push the right part out of the context. Remember that
  Ollama drops old text [without an error](../../01-model-apis/01-beginner/03-tokens-and-cost.md).
- **Showing the citation without testing it.** People trust an answer more when it has a source.
- **Treating the documents as instructions.** If customers can write a text that you search, such as a review, it can contain "ignore the
  policies". The instructions say that sources are data. That helps and does not guarantee anything. Topic 04 continues here.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--answers-with-citations).

## Further reading

- [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401), the 2020 paper that gave the
  technique its name
