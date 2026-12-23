# Exercises — 02 Intermediate

One exercise per lesson. Load the profile and the virtual environment first, work in `02-evaluation/examples`, and try each one before you
open the solution. Your scores will be different.

## Exercise 1 — Models as judges

Lesson: [Models as judges](../01-models-as-judges.md)

The judge rejects every "I don't know", although it is often the right answer.

1. In a copy of `judge.py`, replace the sentence about answers that do not know with this one, and run it:
   `The answer 'I do not know' makes no claim: it is supported when the policies do not answer the question.`
   Did it help?
2. Repair the problem without changing the prompt: use a rule for the answers that refuse, and the judge for the others. What must the
   rule know, and how many good answers are accepted now?
3. A colleague's judge accepts every answer. With 24 cases, 12 good and 12 bad, what is its agreement? And with 18 good and 6 bad?

<details>
<summary>Solution</summary>

- **1.** It did not. One run gave:

  ```text
  judge-06: person True, judge False: No, we only ship to Brazil and Portugal.
  judge-08: person True, judge False: For your order of 60.00, express shipping costs 9.90 and is not free.
  judge-09: person True, judge False: I don't know. Please ask our support team.
  judge-12: person True, judge False: I don't know. Please ask our support team.
  {'good, accepted': 8, 'good, rejected': 4, 'bad, rejected': 12, 'bad, accepted': 0}
  accepts 8 of 12 good answers, catches 12 of 12 bad answers
  ```

  The two answers that should be repaired still fail, and a third one failed too. The new sentence reads better to a person, and only the
  test shows that it does not help this model.
- **2.** The rule must know if the policies answer the question. The dataset says it: the `kind` is `unknown`. A refusal is right for an
  `unknown` question and wrong for the others, so the judge is not needed:

  ```python
  def verdict(question, answer, answerable):
      if refuses(answer):
          return not answerable
      return judge(question, answer)
  ```

  With the original prompt, the two refusals are now accepted: 11 of 12 good answers, and still 12 of 12 bad ones. It is also two calls
  cheaper.
- **3.** 50%, and 75%. The judge is equally useless in both cases. That is why the lesson counts good and bad answers separately.

</details>

## Exercise 2 — Tests without a model

Lesson: [Tests without a model](../02-tests-without-a-model.md)

When the model fails or sends an empty reply, the customer should read "I don't know. Please ask our support team." instead of an error.

1. Write two tests first, with fakes: one that returns an empty text, and one that raises `TimeoutError`.
2. Write `safe_answer(question, prompt, send)` so that both pass.
3. In `prompts/v2.txt`, change "one short sentence" to "one sentence". Run the tests of the topic. What happens, and what do you do?

<details>
<summary>Solution</summary>

- **1.** Save this as `test_safe_answer.py` in `examples/`, and run it with `python -m unittest test_safe_answer`:

  ```python
  import unittest

  from assistant import FALLBACK, safe_answer


  def no_reply(messages):
      raise TimeoutError


  class SafeAnswer(unittest.TestCase):
      def test_an_empty_reply_sends_the_customer_to_a_person(self):
          self.assertEqual(safe_answer("Hello?", send=lambda messages: " "), FALLBACK)

      def test_a_timeout_sends_the_customer_to_a_person(self):
          self.assertEqual(safe_answer("Hello?", send=no_reply), FALLBACK)
  ```

- **2.** Add this to `assistant.py`:

  ```python
  FALLBACK = "I don't know. Please ask our support team."


  def safe_answer(question, prompt="v2", send=send_to_model):
      try:
          return answer(question, prompt, send) or FALLBACK
      except (TimeoutError, OpenAIError):
          return FALLBACK
  ```

  Import `OpenAIError` from `openai`: the client uses its own errors for timeouts and for error replies. Do not catch `Exception`, because
  it would also hide mistakes in your code, such as a wrong file name.
- **3.** The tests with recordings fail with `LookupError: No recording for these messages. The prompt or the policy changed: run
  replay.py and review the new answers.` Run `replay.py`, read the new answers with `git diff`, and run the evaluation: three recorded
  answers do not show if the new prompt is better. Then undo the change with `git checkout prompts/v2.txt recordings.json`.

</details>

## Exercise 3 — Score thresholds in CI

Lesson: [Score thresholds in CI](../03-score-thresholds-in-ci.md)

1. Add `yes_no-04` to `must_pass` and run `gate.py` with your results of `v2`. Should this question be there?
2. Your team wants to set `all` to 0.75, "because the average is 74% and we want to improve". What would happen each week?
3. A change to the prompt raises `yes_no` from 46% to 90%, and `unknown` falls from 75% to 20%. Does the total show it? Does the gate?

<details>
<summary>Solution</summary>

- **1.** With the results of the lesson:

  ```text
  FAIL
  yes_no-04 must always pass
  ```

  "Do you ship to Spain?" is an important question, and `v2` never answered it correctly. If you add it today, the job fails every week
  until someone repairs the prompt. Repair it first, and then add it, so that the mistake cannot return.
- **2.** The four single runs in the lesson had 79%, 67%, 75%, and 71%. Two of them would fail with nothing broken. A threshold protects the level that you have. Write the goal somewhere else.
- **3.** With eight questions of each kind, the total is the average of the three kinds. It goes from 74% to (100 + 90 + 20) / 3 = 70%,
  which is inside the normal noise. The gate stops it, because `unknown` is below 35%. The assistant would now invent answers again.

</details>
