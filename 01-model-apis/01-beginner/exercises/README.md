# Exercises — 01 Beginner

One exercise per lesson. Load the profile and the virtual environment first, and try each one before you open the solution. To import
`connection`, save your Python files in `01-model-apis/01-beginner/examples/`, or set `PYTHONPATH` to that folder.

Your answers will be worded differently from the ones shown.

## Exercise 1 — Your first call

Lesson: [Your first call](../01-your-first-call.md)

1. Add a system message so that the model answers in Portuguese.
2. Set `max_completion_tokens` to 5. What is `finish_reason`, and is the answer usable?
3. Set `LLM_MODEL=nope` for one run of `first-call.sh`. What do you get?

<details>
<summary>Solution</summary>

- **1.** Put this before the user message:

  ```json
  {"role": "system", "content": "Always answer in Portuguese."},
  ```

  One answer was `Uma esticker é uma pequena adição de papel que pode ser colada (...)`. The language is right, and the word
  "esticker" does not exist. Small models are weaker in languages other than English.
- **2.** `length`. The answer is cut, so a program must not use it.
- **3.** `LLM_MODEL=nope 01-model-apis/01-beginner/examples/first-call.sh` shows status `404` and the message `model 'nope' not found`.

</details>

## Exercise 2 — Messages and context

Lesson: [Messages, roles, and context](../02-messages-and-context.md)

Write a program that sends four user messages in one conversation, keeps the history, and prints the input tokens of each call. Make
the last question depend on the first message.

<details>
<summary>Solution</summary>

```python
from connection import MODEL, OPTIONS, client

messages = [{"role": "system", "content": "You are the assistant of the LeLe Shop. Answer in one short sentence."}]
for text in ("Hi, I'm Ana.", "I like cats and the color green.", "Suggest one sticker for me.", "What is my name?"):
    messages.append({"role": "user", "content": text})
    reply = client.chat.completions.create(model=MODEL, messages=messages, max_completion_tokens=100, **OPTIONS)
    answer = reply.choices[0].message.content
    messages.append({"role": "assistant", "content": answer})
    print(f"[{reply.usage.prompt_tokens:3} input tokens] {answer}")
```

```text
[ 39 input tokens] Hello Ana! How can I assist you today?
[ 67 input tokens] That sounds like a lovely combination of interests, Ana! Let me know if you need assistance (...)
[110 input tokens] Since I can't browse physical stores in real-time to see current inventory, here is (...)
[183 input tokens] My name is **Assistant LeLe**. How can I assist you today, Ana?
```

The input grows on every call, because the whole history is sent again.

Look at the last answer. The question was "What is **my** name?", and the model gave its own, while it calls the user Ana in the same
line. It had the information and used it badly. Sending the context is necessary, but it does not guarantee a right answer.

</details>

## Exercise 3 — Tokens and cost

Lesson: [Tokens, the context window, and cost](../03-tokens-and-cost.md)

1. A feature makes 500 calls on each of 22 working days a month, with 3,000 input and 200 output tokens per call. What does it cost with
   the small hosted model of the lesson?
2. The team removes old messages, and the input falls to 1,000 tokens. How much do they save?
3. Your program sends a long document and gets a strange answer. Which number do you check first?

<details>
<summary>Solution</summary>

```python
from cost import PRICES, monthly_cost

small = PRICES["small hosted model"]
print(monthly_cost(small, 500 * 22, 3_000, 200))  # 4.4
print(monthly_cost(small, 500 * 22, 1_000, 200))  # 2.2
```

- **1.** 4.40 dollars a month.
- **2.** 2.20 dollars, or half. Here most of the cost is input.
- **3.** `usage.prompt_tokens`. If it is much smaller than the document, the server cut your input.

</details>

## Exercise 4 — Why answers vary

Lesson: [Why the same question gets different answers](../04-why-answers-vary.md)

Ask "Is 51 a prime number? Reply with yes or no only." ten times, and print how many answers were correct. Accept `No`, `no`, and `No.`.
Then run your program again. Can you say how good the model is at this question?

<details>
<summary>Solution</summary>

```python
from connection import MODEL, OPTIONS, client

RUNS = 10
QUESTION = "Is 51 a prime number? Reply with yes or no only."


def is_correct(text):
    return text.strip().strip(".!").lower() == "no"


correct = 0
for _ in range(RUNS):
    reply = client.chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": QUESTION}], max_completion_tokens=5, **OPTIONS
    )
    correct += is_correct(reply.choices[0].message.content)
print(f"{correct} of {RUNS} correct")
```

```text
8 of 10 correct
```

A second run gave `5 of 10 correct`. (51 is 3 × 17, so the answer is no.)

Ten calls are not enough for a precise number: the two runs together say "about 13 of 20". They are enough to see that the model is
unreliable here, which one lucky answer would have hidden. For arithmetic, use code instead of a model.

</details>
