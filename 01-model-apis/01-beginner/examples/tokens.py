"""Count tokens, see a cut answer, and see what happens when the context window overflows."""

from connection import MODEL, OPTIONS, client


def call(messages, limit=5):
    return client.chat.completions.create(model=MODEL, messages=messages, max_completion_tokens=limit, **OPTIONS)


def user(text):
    return [{"role": "user", "content": text}]


print("--- tokens in different texts")
# Every request carries a few extra tokens for the message structure. Measure them, then subtract them.
overhead = call(user("a")).usage.prompt_tokens - 1
for text in (
    "Opened sticker packs cannot be returned.",
    "Pacotes de adesivos abertos não podem ser devolvidos.",
    "LELE-STK-000184-XZ",
    '{"product": "LeLe mug", "quantity": 2}',
):
    tokens = call(user(text)).usage.prompt_tokens - overhead
    print(f"{tokens:3} tokens, {len(text):3} characters: {text}")

print("--- an answer that reaches the limit")
reply = call(user("Describe a sticker shop in three sentences."), limit=15)
print(repr(reply.choices[0].message.content))
print("finish_reason:", reply.choices[0].finish_reason, "| output tokens:", reply.usage.completion_tokens)

print("--- a conversation larger than the context window")
secret = "Remember this: the warehouse code is 7315."
filler = "Stickers are made of paper or vinyl and have glue on one side. "
for repeats in (100, 400):
    messages = [
        {"role": "user", "content": secret},
        {"role": "assistant", "content": "I will remember it."},
        {"role": "user", "content": filler * repeats},
        {"role": "assistant", "content": "Thank you."},
        {"role": "user", "content": "What is the warehouse code? Reply with the number, or with UNKNOWN."},
    ]
    reply = call(messages, limit=30)
    print(f"{repeats} sentences, {reply.usage.prompt_tokens} input tokens:", reply.choices[0].message.content)
