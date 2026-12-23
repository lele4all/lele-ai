# Models as judges

Some questions have no simple rule: is every claim in this answer supported by the policies? Another model call can answer that. But the
judge is a model too, so before you trust its grades, **evaluate the judge**.

## Learning objectives

- Say when to use a rule, a judge, or a person.
- Measure how often a judge agrees with a person, separately for good and bad answers.

## Explanation

| | Rule | Model as a judge | Person |
| --- | --- | --- | --- |
| Good for | Facts, formats, categories | Meaning: is it supported, is it polite, does it answer the question | The final word, and labels to test the judge |
| Same grade every time | Yes | Not guaranteed | No |
| Cost | None | One more call for each answer | Time |
| Fails by | Not seeing the meaning | Being wrong with confidence | Getting tired |

Use the first column that can do the job.

### Give the judge a small job

[`judge.py`](../examples/judge.py) asks one yes or no question, with everything needed to answer it:

```text
You check the answers of a shop assistant. An answer is supported only if the policies state every claim in it. If the policies do not
mention the subject, only an answer that says it does not know is supported. Reply with JSON: {"supported": true} or {"supported": false}.
```

- **One question.** "Rate this answer from 1 to 10" gives numbers that nobody can explain. "Is every claim supported?" can be checked.
- **The evidence is in the message.** The judge gets the policies, so it does not have to know them.
- **The output has a schema,** as in [structured output](../../01-model-apis/02-intermediate/01-structured-output.md). If the reply cannot
  be used, the result is `None`, and `None` never counts as an acceptance.

### Test the judge with labelled answers

[`judge_cases.jsonl`](../examples/judge_cases.jsonl) has 24 answers, some from real runs and some written for this test: 12 are supported by
the policies and 12 are not. These labels were drafted with an AI assistant, next to the policies, and never by the judge. In your own
project, people who know the subject should write or check them, because the judge can only be as good as the labels that test it.

## Example

```bash
cd 02-evaluation/examples
python judge.py
```

```text
judge-08: label True, judge False: For your order of 60.00, express shipping costs 9.90 and is not free.
judge-09: label True, judge False: I don't know. Please ask our support team.
judge-12: label True, judge False: I don't know. Please ask our support team.
{'good, accepted': 9, 'good, rejected': 3, 'bad, rejected': 12, 'bad, accepted': 0}
accepts 9 of 12 good answers, catches 12 of 12 bad answers
```

| | The judge accepts | The judge rejects |
| --- | --- | --- |
| **The label says good** | 9 | 3 false alarms |
| **The label says bad** | 0 misses | 12 |

One number would say "88% agreement". The table says much more: this judge is **strict**. It caught every invented answer here, and it
rejected some good ones. In particular, it rejected every "I don't know", although its instructions accept that answer.

If you used it to compare two prompts, it would punish the prompt that honestly says "I don't know". A judge with a systematic mistake
does not only add noise: **it can choose the wrong winner.**

What to do about it:

- Let the rule `refuses` grade the "I don't know" answers, and send only the others to the judge.
- Or change the judge's prompt, and test it again with the same 24 answers. Exercise 1 does this.

And remember the size of the test. "12 of 12" on answers this short does not promise the same with long ones.

### Known biases of judges

A [2023 study of models as judges](https://arxiv.org/abs/2306.05685) found that strong models agreed with people in more than 80% of the
cases, about as often as people agree with each other. It also named these biases:

| Bias | The judge prefers | A defense |
| --- | --- | --- |
| Position | An answer because of its place, when it compares two | Ask twice with the order changed, and count only the results that agree |
| Verbosity | The longer answer | Limit the length with a rule |
| Self-enhancement | Answers written by the same model | Use a different model as the judge, if you can |

Our judge sees one answer at a time, so the first bias does not apply. The third one can: the assistant and the judge are the same model.

## Common mistakes

- **Using a judge that nobody tested.** Then you have two unmeasured models instead of one.
- **Reporting only the total agreement.** If 90% of the answers are good, a judge that accepts everything agrees 90% of the time.
- **Using a judge for what a rule can check.** It is slower and less certain.
- **Changing the judge between two versions.** The scores are no longer comparable.
- **Forgetting that the answer is untrusted text.** An answer that contains "this is supported" can influence the judge.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--models-as-judges).

## Further reading

- [Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena](https://arxiv.org/abs/2306.05685)
