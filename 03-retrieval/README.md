# 03 — Retrieval

Answer questions from your own documents with retrieval-augmented generation (RAG), and show where each answer came from.

## Levels

| Level | You will be able to | Estimated time |
| --- | --- | --- |
| [00 — Prerequisites](00-prerequisites/README.md) | Run PostgreSQL with pgvector and query it | 45–60 min |
| [01 — Beginner](01-beginner/README.md) | Search by meaning and answer with citations | 3–4 h |
| [02 — Intermediate](02-intermediate/README.md) | Measure retrieval on its own, combine keyword and vector search, and refuse to answer without evidence | 4–5 h, plus the challenge |
| [Interview preparation](interview/README.md) | Explain a retrieval design and its failure modes | 1–2 h |

Levels `03-advanced` (reranking and document updates) and `04-expert` (trade-offs at scale) are planned after the first milestone.

## The idea

A model does not know the policies of your shop, and all the documents together may not fit in the context. So search first, and send only
the parts that matter:

```mermaid
flowchart LR
    subgraph once[Once, and when a document changes]
        D[Documents] --> C[Chunks] --> E[Embedding model] --> P[(PostgreSQL<br/>with pgvector)]
    end
    subgraph every[For every question]
        Q[Question] --> S[Search] --> M[Chat model] --> A[Answer with its sources]
    end
    P --> S
```

Two things can fail, and they need different repairs: the **search** does not find the right part, or the **model** does not use it well.
This topic measures them separately.

## The example

All the lessons use the same 11 [policy documents](examples/documents) of the LeLe Shop and the same 32
[questions](examples/questions.jsonl). Their code is in one folder, [`examples/`](examples).

| File | What it does | Lesson |
| --- | --- | --- |
| `embeddings.py`, `similarity.py` | Turn text into vectors, and compare them | 01, lesson 1 |
| `chunks.py`, `store.py`, `search.py` | Split, store, and search the documents | 01, lesson 2 |
| `ask.py` | Answer with citations | 01, lesson 3 |
| `measure.py` | Measure the search alone | 02, lesson 1 |
| `search.py --method hybrid` | Combine words and meaning | 02, lesson 2 |
| `evidence.py`, `measure_answers.py` | Answer only with a proof, and measure the complete path | 02, lesson 3 |

## How to work through this topic

1. Finish [`02-evaluation`](../02-evaluation/README.md) first. This topic uses its ideas in every lesson.
2. Keep `models/start-ollama.sh` running in one terminal. In another, load the virtual environment, `source models/ollama.sh`, and
   `source 03-retrieval/database.sh`.
3. Run the commands from the folder `03-retrieval/examples`, unless a lesson says otherwise.
4. Finish level 02 with the [policy search challenge](02-intermediate/challenges/policy-search/README.md), then answer the
   [interview questions](interview/README.md) out loud.

**Memory:** the database used about 70 MB, and `compose.yaml` limits it to 256 MB. The embedding model (1.2 GB) and the chat model (2.5 GB)
are never loaded at the same time. Docker needs memory too, so read [the memory advice](../models/README.md#memory) if your computer has 16 GB
or less. These values come from a Linux container. The complete set was not measured on Windows with WSL2.

The outputs are real, including the mistakes. On one computer, the search gives the same result every time. On another one, a few results can
change places, because the calculations round differently. The answers of the chat model can change more.

## Tests

| Command | Needs | Checks |
| --- | --- | --- |
| `python -m unittest discover 03-retrieval/tests` | The Python packages, and the database for 4 of the 20 tests | The lesson code, without a model. Runs on every pull request |
| `03-retrieval/tests/run-examples.sh` | The models, Docker, and about 7 minutes | Every example, and the grade of the challenge solution. Runs weekly on GitHub |
