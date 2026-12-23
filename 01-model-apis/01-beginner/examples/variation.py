"""Ask the same question several times and count the distinct answers."""

import sys
from collections import Counter

from connection import MODEL, OPTIONS, client

RUNS = int(sys.argv[1]) if len(sys.argv) > 1 else 5


def answers(question, **settings):
    replies = Counter()
    for _ in range(RUNS):
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": question}],
            max_completion_tokens=30,
            **settings,
            **OPTIONS,
        )
        replies[reply.choices[0].message.content.strip()] += 1
    return replies


def show(title, replies):
    print(f"--- {title}: {RUNS} calls, distinct answers: {len(replies)}")
    for text, count in replies.most_common():
        print(f"{count} x {text}")


NAME = "Invent a name for a sticker shop. Reply with the name only."
FACT = "What is the capital of Portugal? Reply with the city only."

show("open question, default settings", answers(NAME))
show("open question, temperature 0", answers(NAME, temperature=0))
show("open question, temperature 1 and a fixed seed", answers(NAME, temperature=1, seed=7))
show("factual question, default settings", answers(FACT))
