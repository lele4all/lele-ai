# 01 — Beginner

Build a small RAG system, one part at a time: compare texts by meaning, store the documents, and answer with the source.

## Learning objectives

By the end of this level you will be able to:

- Explain what an embedding is, and what a similarity number does and does not mean.
- Split documents into chunks and store them with their vectors.
- Answer a question from the chunks that a search found, and link the answer to its source.

## Expected outcome

`ask.py` answers "I was out when the driver came. What happens to my parcel?" from a policy that does not contain the words "driver" or
"parcel", and names the section it used.

## Prerequisites

- [00 — Prerequisites](../00-prerequisites/README.md), with the database running.
- The embedding model, a download of 639 MB: `source models/ollama.sh && ollama pull "$LLM_EMBEDDING_MODEL"`.

## Estimated time

3–4 hours.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Embeddings and similarity](01-embeddings-and-similarity.md) | 45 min |
| 2 | [Splitting and storing documents](02-splitting-and-storing-documents.md) | 60 min |
| 3 | [Answers with citations](03-answers-with-citations.md) | 60 min |

Exercises for every lesson, with solutions, are in [exercises/](exercises/README.md).

The outputs come from `qwen3-embedding:0.6b` and `qwen3.5:2b-q4_K_M` on Ollama 0.40.25.
