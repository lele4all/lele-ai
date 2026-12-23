"""The feature we evaluate: an assistant that answers questions about the shop's policies."""

import sys
from pathlib import Path

from connection import MODEL, OPTIONS, client

HERE = Path(__file__).parent
POLICY = (HERE / "policy.txt").read_text()


def build_messages(question, prompt):
    """Return the messages for one question. `prompt` is the name of a file in prompts/, such as "v1"."""
    instructions = (HERE / "prompts" / f"{prompt}.txt").read_text()
    return [
        {"role": "system", "content": f"{instructions}\n{POLICY}"},
        {"role": "user", "content": question},
    ]


def send_to_model(messages):
    reply = client.chat.completions.create(model=MODEL, messages=messages, max_completion_tokens=100, **OPTIONS)
    return reply.choices[0].message.content or ""


def answer(question, prompt="v1", send=send_to_model):
    """Answer one question. Tests replace `send`, so they need no model."""
    return send(build_messages(question, prompt)).strip()


if __name__ == "__main__":
    question = sys.argv[1] if len(sys.argv) > 1 else "Can I return an opened sticker pack?"
    for prompt in ("v1", "v2"):
        print(f"{prompt}: {answer(question, prompt)}")
