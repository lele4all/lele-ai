"""Turn texts into vectors with the embedding model of the sourced profile."""

import os

from connection import client

try:
    MODEL = os.environ["LLM_EMBEDDING_MODEL"]
except KeyError:
    raise SystemExit("LLM_EMBEDDING_MODEL is not set. Run: source models/ollama.sh") from None

BATCH = 16


def embed(texts):
    """Return one vector for each text, in the same order."""
    vectors = []
    for start in range(0, len(texts), BATCH):
        reply = client.embeddings.create(model=MODEL, input=texts[start : start + BATCH], encoding_format="float")
        vectors += [item.embedding for item in sorted(reply.data, key=lambda item: item.index)]
    return vectors


def embed_question(question):
    """The makers of this model recommend an instruction before a question, and none before a document."""
    task = "Given a customer question, retrieve the shop policies that answer it"
    return embed([f"Instruct: {task}\nQuery: {question}"])[0]
