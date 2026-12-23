# Embeddings and similarity

A customer asks "When do I get my cash back?", and the policy says "The shop refunds the money within 7 business days". They share no
important word. A search that compares words finds nothing. A search by meaning does.

## Learning objectives

- Explain an embedding without mathematics.
- Compare texts by similarity, and say what the number cannot tell you.

## Explanation

An **embedding model** reads a text and returns a list of numbers, a **vector**. Texts with a similar meaning get vectors that point in a
similar direction. The example of the last level had two dimensions that a person chose. Here there are 1,024, the model learned them, and no single number
has a name.

| | Chat model | Embedding model |
| --- | --- | --- |
| Returns | Text | A vector of a fixed size |
| Same input | The answer can change | The same vector, apart from tiny rounding differences |
| Used for | Answering | Searching, grouping, finding duplicates |

[`embeddings.py`](../examples/embeddings.py) calls the `/embeddings` address of the same server. Two details matter:

- **The model of the question and the model of the documents must be the same.** Vectors of two models cannot be compared, even with the same
  size.
- **This model expects an instruction before a question,** and none before a document. Its [model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
  shows the format. Other models have other rules, so read the card.

## Example

```bash
cd 03-retrieval/examples
python similarity.py
```

```text
1024 numbers, starting with [-0.045, 0.048, -0.005, -0.066]
When do I get my cash back?
  0.62  The shop refunds the money within 7 business days after the item reaches the warehouse.
  0.44  The shop accepts credit cards and bank transfers. It does not accept cash or checks.
  0.53  Customers can return an item within 30 days of delivery.
  0.36  A steel bottle of 750 ml that keeps drinks cold for 24 hours.
```

The right sentence is first, although only the second one contains "cash". The sentence about returns is second, because it is a close subject.
The bottle is last, and it still has 0.36.

### What the number means

It is good for **ordering** texts for the same question. It is not a percentage of correctness:

- 0.62 is not "62% sure". With another model, the same pair can have 0.85 or 0.40.
- Unrelated texts do not reach 0.
- **Similar is not the same as true.** "Is the hoodie made of organic cotton?" is very similar to the text about the hoodie, which never says
  if the cotton is organic. [Level 02](../02-intermediate/03-refusing-without-evidence.md) deals with this.

## Common mistakes

- **Changing the embedding model and keeping the old vectors.** Create all of them again.
- **Copying a limit such as "above 0.8" from an article.** It belongs to another model and other documents.
- **Forgetting the instruction.** Nothing fails, and the search quietly gets worse. Exercise 1 of level 02 measures how much.
- **Sending private documents to a hosted embedding service without checking its terms.** An embedding call sends the complete text.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--embeddings-and-similarity).

## Further reading

- [Qwen3-Embedding-0.6B: model card](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B)
