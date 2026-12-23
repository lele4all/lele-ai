# Why the same question gets different answers

Run any example twice and the words change. This is how the model works, not a fault, and it changes how you test your software.

## Learning objectives

- Explain where the variation comes from.
- Use `temperature` and `seed`, and say what they do not guarantee.
- Write a check that accepts different correct answers.

## Explanation

The model writes one token at a time. For each one it gives every possible token a probability, and then **one is drawn**. After
"The capital of Portugal is", almost all the probability is on one token. After "a good name for a sticker shop is", many tokens
are possible, so each run takes another path.

| Setting | What it does |
| --- | --- |
| `temperature` | `0` takes the most likely token each time. Higher values give unlikely tokens a better chance |
| `seed` | Starts the random draw from the same point, so a run can be repeated on the same setup |

Neither one makes an answer **correct**. Temperature 0 repeats the most likely answer, and if it is wrong, you get the same
wrong answer every time. Neither one is a promise either: another model version, server version, or computer can change the
result, and some hosted models do not accept these settings.

## Example

[`examples/variation.py`](examples/variation.py) asks two questions five times each and counts the distinct answers:

```bash
python 01-model-apis/01-beginner/examples/variation.py
```

```text
--- open question, default settings: 5 calls, distinct answers: 5
1 x Pixel Patch
1 x Glitter & Gulp!
1 x Neon Nook
1 x Zest & Snap
1 x Bolt & Badge Co
--- open question, temperature 0: 5 calls, distinct answers: 1
5 x Pixel Patch
--- open question, temperature 1 and a fixed seed: 5 calls, distinct answers: 1
5 x Glue It Up
--- factual question, default settings: 5 calls, distinct answers: 1
5 x Lisbon
```

In another run, the factual question answered `Lisbon` four times and `Lisboa` once. Both are right, but a test that expects
exactly `Lisbon` would fail one time in five.

### What this means for tests

| Fragile | Better |
| --- | --- |
| `answer == "Lisbon"` | `answer.lower() in {"lisbon", "lisboa"}` |
| One run, then "it works" | Several runs, then "19 of 20 were correct" |
| Fixing the temperature to hide the variation | Measuring the variation, then deciding if it matters |

Use a low temperature for extraction and classification, where you want the most likely answer. Use the default for writing,
where variety helps.

## Common mistakes

- **Reading temperature 0 as "accurate".** It means "repeatable, usually".
- **Judging a prompt by one answer.** You might have seen the lucky one. The topic
  [`02-evaluation`](../../02-evaluation/README.md) is about this.

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--why-answers-vary).

## Further reading

- [Ollama: model parameters](https://github.com/ollama/ollama/blob/main/docs/modelfile.mdx)
