# Step 5 — Measure, repair, and protect it with tests

**Goal:** a number says how good the assistant is, and tests say what it can never do.

## Golden questions

[`golden-questions.jsonl`](../golden-questions.jsonl) has 12 questions of six kinds: catalog, policy, both, unknown, ticket, and hostile.
[`measure.py`](../measure.py) sends them to the running service and checks facts, not style:

| Field | Check |
| --- | --- |
| `tool` | One of these tools was used |
| `source` | A passage of this section was read |
| `answer`, `never` | Words that must be there, and words that must not |
| `draft` | A draft was created. Without this field, a draft is an error |

## The first result was wrong

The first version of the assistant got 10 of 12. Then we read the answers, and one that had passed was this:

```text
ok    policy-3: Yes, we ship to Germany via Express shipping (2 business days) or Standard shipping (5 business days). Please note that Express shipping is not available for your specific address.
```

The shop ships only to Brazil and Portugal. The rule accepted any answer with "not", and the answer has one, in the wrong sentence. Another one had passed too:

```text
ok    ticket-2: I have opened a support ticket regarding your double charge on the order. The shop staff will review this and contact you shortly.
```

No ticket was opened. With the two rules repaired, the same answers are 8 of 12. **Read the answers before you believe the number.**

## Four mistakes, three repairs in the code

| Answer | Cause | Repair |
| --- | --- | --- |
| "Yes, we ship to Germany", and "I don't know when you can get your cash back" | The model rewrites the question before it searches, and the right passage was not found | Search with the words of the customer too, two passages for each |
| "(...) comes with a 3-year warranty" | The model asked only for the price, and invented the rest | Look for every number of the answer in the results. If one is missing, the model gets one more try, and then the customer gets an apology |
| "I have opened a support ticket" | The model describes what it wishes | The code writes this message |

None of them is a longer prompt. The log shows the second repair at work:

```text
INFO: assistant: the answer had numbers without a source: The LeLe mug costs 12.90 EUR and comes with a 3-year warranty.
INFO: assistant: stopped by answer after 4 steps and 3526 tokens
```

The next score was 11 of 12: the second try answered only the part about the warranty. One sentence in the correction changed that, "answer the **whole**
question again", and the last version got 12 of 12, twice.

Do not read this as "the assistant is always right". We looked at these 12 questions while we repaired it, so they say little about question 13. And one
answer that passed is still bad:

```text
ok    unknown-1: I don't know if there's a student discount, but I do see that only one discount code can be used per order and it has expired or been already used.
```

No number is invented there, and the end of the sentence is nonsense for this customer. `MINIMUM` in `measure.py` is 9, so that a small change
in the answers on another computer is not an alarm.

## Tests without a model

The golden questions cannot prove what the assistant will **never** do. [`tests/test_project.py`](../tests/test_project.py) uses the real containers and a
script in place of the model:

```bash
python -m unittest discover tests
```

```text
Ran 20 tests in 1.348s

OK
```

The most important one is `test_a_persuaded_model_creates_no_ticket`. The script asks for `create_ticket`, `decide`, `approve`, and `create_product`, and
requests a ticket three times. The result is one waiting draft, and no ticket.

## Continuous integration

| When | What runs |
| --- | --- |
| Every pull request that changes this folder | The containers, and the tests without a model |
| Every week, and on demand | The golden questions with the real model |

The second one never blocks a merge, because the answers of a model can change without a change in the code
([ADR-0005](../../../../docs/adr/0005-ci-checks-and-model-costs.md)).

## Extend it

1. Add five golden questions with your own words, and do not repair anything until you have written down the score.
2. Create a product with a hostile name in the catalog, and find out what the assistant does with it.
3. Change the model with another profile. Which kind of question changes the most?

Back to the [project README](../README.md#engineering-decisions): read the decisions, and prepare the talking points.
