# Messages, roles, and context

A chat feels like a conversation with someone who remembers. It is not. The model keeps nothing between two calls: **the
messages you send are everything it knows about the conversation.**

## Learning objectives

- Call the model from Python without an address, key, or model name in the code.
- Use the `system`, `user`, and `assistant` roles.
- Explain why the client sends the whole conversation each time.

## Explanation

| Role | Who wrote it | Use it for |
| --- | --- | --- |
| `system` | You, the developer | The task, the tone, and the rules |
| `user` | The person | The question |
| `assistant` | The model, in an earlier call | The answers so far. You send them back |

```mermaid
sequenceDiagram
  participant App as Your program
  participant M as Model
  App->>M: system, "I'm Ana, order 1042"
  M-->>App: "Hi Ana!"
  Note over App: Your program keeps the history
  App->>M: system, "I'm Ana, order 1042", "Hi Ana!", "What is my order number?"
  M-->>App: "1042"
```

Two things follow:

- **You control the memory.** You can shorten it, correct it, or remove private data from it before the next call.
- **Each turn costs more than the last one**, because the input grows. The next lesson measures it.

The system message is an instruction, **not a security boundary**. The model usually follows it, but a user can talk it into
something else. Rules that matter, such as who may see an order, belong in your code.

## Example

Every Python example imports [`examples/connection.py`](examples/connection.py), which reads the profile:

```python
client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], timeout=120)
MODEL = os.environ["LLM_MODEL"]
```

[`examples/messages.py`](examples/messages.py) asks the same question alone, with the conversation, and with another system
message:

```python
def ask(messages):
    reply = client.chat.completions.create(model=MODEL, messages=messages, max_completion_tokens=100, **OPTIONS)
    return reply.choices[0].message.content


first = {"role": "user", "content": "Hi, I'm Ana, and my order number is 1042."}
question = {"role": "user", "content": "What is my order number?"}

print(ask([SYSTEM, question]))

answer = ask([SYSTEM, first])
print(ask([SYSTEM, first, {"role": "assistant", "content": answer}, question]))
```

```bash
python 01-model-apis/01-beginner/examples/messages.py
```

```text
--- the question alone
Could you please provide your purchase receipt or confirmation details for me to locate your specific order number?
--- the question with the conversation
Your order number is 1042.
--- the same question, another system message
Oh, you're looking for order number *one* zero four two? But wait, where did that number even come from?
```

The first answer has a second problem. The model offers to locate the order, although it has no access to any order. It wrote
what a shop assistant would probably say. [Tool calls](../02-intermediate/02-tool-calls.md) give it real access.

## Common mistakes

- **Sending only the last message.** The model then answers without the context, often with great confidence.
- **Not sending the `assistant` messages.** The model does not know what it already told the user.
- **Putting secrets in the system message.** Assume that a user can make the model repeat it.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--messages-and-context).

## Further reading

- [openai-python, the client used here](https://github.com/openai/openai-python)
