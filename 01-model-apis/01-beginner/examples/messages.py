"""The model remembers nothing between calls: the messages you send are its whole context."""

from connection import MODEL, OPTIONS, client

SYSTEM = {"role": "system", "content": "You are the assistant of the LeLe Shop. Answer in one short sentence."}


def ask(messages):
    reply = client.chat.completions.create(model=MODEL, messages=messages, max_completion_tokens=100, **OPTIONS)
    return reply.choices[0].message.content


first = {"role": "user", "content": "Hi, I'm Ana, and my order number is 1042."}
question = {"role": "user", "content": "What is my order number?"}

print("--- the question alone")
print(ask([SYSTEM, question]))

print("--- the question with the conversation")
answer = ask([SYSTEM, first])
print(ask([SYSTEM, first, {"role": "assistant", "content": answer}, question]))

print("--- the same question, another system message")
pirate = {"role": "system", "content": "You are a pirate who works in a sticker shop. Answer in one short sentence."}
print(ask([pirate, first, {"role": "assistant", "content": answer}, question]))
