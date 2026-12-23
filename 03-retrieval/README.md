# 03 — Retrieval

Answer questions from your own documents with retrieval-augmented generation (RAG), and show where each answer came from.

## Levels

The lessons are not written yet. This outline lists what each level will contain
([ADR-0011](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0011-repository-creation-and-work-in-progress-limit.md)).

| Level | You will be able to |
| --- | --- |
| 00 — Prerequisites | Run PostgreSQL with pgvector and query it |
| 01 — Beginner | Search by meaning and answer with citations |
| 02 — Intermediate | Measure retrieval on its own, combine keyword and vector search, and refuse to answer without evidence |
| Interview preparation | Explain a retrieval design and its failure modes |

Levels `03-advanced` (reranking and document updates) and `04-expert` (trade-offs at scale) are planned after the first milestone.

## Planned lessons

### 00 — Prerequisites

1. PostgreSQL with pgvector, in a container.

### 01 — Beginner

1. Embeddings and similarity.
2. Splitting and storing documents.
3. Answers with citations.

### 02 — Intermediate

1. Measuring retrieval separately from the answer.
2. Keyword plus vector search.
3. Refusing when there is no evidence.

Challenge: make the shop's policy search find answers that use different words from the question, without lowering its score elsewhere.
