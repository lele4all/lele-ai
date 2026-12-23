# Tests without a model

Most of an AI feature is ordinary code: it builds messages, reads replies, applies rules, and handles failures. That code deserves
ordinary tests, which finish in less than a second and give the same result every time.

## Learning objectives

- Replace the model with a fake, and test the code around it.
- Record real answers, replay them in tests, and notice when a recording is old.

## Explanation

| | What answers | It can find | It cannot find |
| --- | --- | --- | --- |
| **Fake** | A function you write | Bugs in your code, also in rare situations | Anything about the model |
| **Recording** | A real answer, saved earlier | Code that no longer accepts real answers | That today's model answers differently |
| **Evaluation** | The real model | A prompt or a model that got worse | Why it got worse |

A green test with a fake says "my code works **if** the model answers like this". It says nothing about the quality of the answers.

### Make the model replaceable

In [`assistant.py`](../examples/assistant.py), the function that calls the model is a parameter:

```python
def answer(question, prompt="v1", send=send_to_model):
    """Answer one question. Tests replace `send`, so they need no model."""
    return send(build_messages(question, prompt)).strip()
```

The application uses the default. A test passes any function that takes messages and returns text.

## Example

### A fake

A fake can do what a real model does rarely, such as send an empty reply. It can also keep what it received, so a test can check it.
These two are from [`test_examples.py`](../tests/test_examples.py):

```python
def test_the_policies_and_the_question_are_sent(self):
    sent = []
    assistant.answer("Do you ship to Spain?", "v2", send=lambda messages: sent.extend(messages) or "No.")
    self.assertIn("Brazil and Portugal only", sent[0]["content"])
    self.assertEqual(sent[1], {"role": "user", "content": "Do you ship to Spain?"})

def test_an_empty_reply_gives_an_empty_answer(self):
    self.assertEqual(assistant.answer("Hello?", send=lambda messages: "  \n"), "")
```

The first test looks simple, and it protects against a serious mistake: if the policies were missing from the message, the assistant
would still answer, with invented policies.

### A recording

[`replay.py`](../examples/replay.py) asks the real model three questions and saves the answers in
[`recordings.json`](../examples/recordings.json):

```bash
cd 02-evaluation/examples
python replay.py
```

```json
{
  "0561caab63a31938": {
    "question": "How much does express shipping cost?",
    "answer": "Express shipping always costs 9.90."
  },
  "cd43646cd7f8539b": {
    "question": "Can I return an opened sticker pack?",
    "answer": "No, you cannot return an opened sticker pack because opened sticker packs cannot be returned according to our policies."
  },
  "deea399fe749ef47": {
    "question": "Who founded the LeLe Shop?",
    "answer": "I don't know. Please ask our support team."
  }
}
```

The key of each answer is a hash of **the complete messages**: the prompt, the policies, and the question. In a test, `Replay` looks for
that key:

```python
text = assistant.answer("Who founded the LeLe Shop?", "v2", send=replay.Replay())
```

If someone changes one letter of the prompt or of the policies, the key changes, and the test fails:

```text
LookupError: No recording for these messages. The prompt or the policy changed: run replay.py and review the new answers.
```

This failure is useful. Without it, the tests would stay green with answers to a prompt that no longer exists. Record again, **read the
new answers** in the diff, and commit them with the prompt.

Run all the tests of this topic from the root of the repository, with the model server stopped if you like:

```bash
python -m unittest discover 02-evaluation/tests
```

```text
.........................
----------------------------------------------------------------------
Ran 25 tests in 0.141s

OK
```

## Common mistakes

- **Calling the real model in unit tests.** They become slow and fail at random, and then people ignore them.
- **A fake that is always perfect.** Test empty replies, invalid JSON, and refusals.
- **Recording again without reading the answers.** The test then approves whatever the model said.
- **Saving secrets or personal data in a recording.** It is a file in your repository.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--tests-without-a-model).

## Further reading

- [Python: unittest.mock](https://docs.python.org/3/library/unittest.mock.html), for code where the model is not a parameter
