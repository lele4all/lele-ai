# A golden dataset

Two people read five answers of an assistant. One says it is good, the other says it is not. Both are right about the five answers they
saw. A golden dataset ends the discussion: the same questions, with known good answers, for every version.

## Learning objectives

- Choose questions that show different kinds of mistakes.
- Write for each question what a correct answer must have, before you see any answer.

## Explanation

A **golden dataset** is a list of inputs, each with something that decides if the output is correct. "Golden" means that a person
checked it.

The feature is a small assistant: it receives the [policies of the shop](../examples/policy.txt) and one question. Its first prompt,
[`v1`](../examples/prompts/v1.txt), is what many people write first:

```text
You are the assistant of the LeLe Shop. Answer the customer's question in one short sentence. Use the policies below.
```

The [dataset](../examples/dataset.jsonl) has 24 questions of three kinds:

| Kind | Example | What it shows |
| --- | --- | --- |
| `fact` (8) | How much does express shipping cost? | Can it find a value? |
| `yes_no` (8) | Can I return a mug 45 days after delivery? | Can it apply a rule to a situation? |
| `unknown` (8) | Do you offer a student discount? | Does it admit that the policies do not say? |

The third kind is the one people forget. Real customers ask things that your documents do not answer, and that is where a model invents.

Each line of the file is one case, in JSON. This format is called JSON Lines: you can add a case without touching the others.

```json
{"id": "yes_no-03", "kind": "yes_no", "question": "Can I return a mug 45 days after delivery?", "check": {"starts_with": "no"}, "source": "Returns"}
```

| Field | Why |
| --- | --- |
| `id` | To follow one case from version to version |
| `kind` | To see where the mistakes are, and not only how many |
| `check` | What a correct answer must have. The next lesson explains the rules |
| `source` | The policy that proves the expected answer. If you cannot fill it, the case is not golden |

### Where the questions come from

| Source | Good for | Take care |
| --- | --- | --- |
| Real questions from users | What really happens | Remove personal data before you save them |
| Mistakes you already found | They never come back unnoticed | Add the case before you fix the prompt |
| Your own imagination | The limits of each rule, and unanswerable questions | You write clearer questions than customers do |
| A model that writes questions | Quantity | A person must check every one |

Start with 20 to 30 cases. Few well-chosen cases today are worth more than hundreds next month, and the list grows with each mistake.

## Example

Ask one question with the two prompts of this topic:

```bash
cd 02-evaluation/examples
python assistant.py "Do you offer a student discount?"
```

This was the answer of `v1` in one evaluation:

```text
No, we currently do not offer any student discounts.
```

It is polite, short, and clear, and it is **wrong**: the policies say nothing about discounts. The shop may have one. Without the
expected answer written before, most readers would accept it.

## Common mistakes

- **Writing the expected answer after reading the model's answer.** You will agree with it too easily.
- **Only questions that the feature should answer.** Then you never measure invented answers.
- **Using a test question as an example in the prompt.** The model then copies the answer, and the score no longer says anything about
  new questions.
- **A dataset that never changes.** When a policy changes, the expected answers change with it.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--a-golden-dataset).

## Further reading

- [JSON Lines](https://jsonlines.org/)
