---
status: accepted
date: 2026-12-22
decision-makers: LeLe maintainer
---

# 0001 — Scope, topics, and levels per topic

## Context and Problem Statement

Artificial Intelligence is a LeLe learning priority: language models, retrieval, agents, and AI-assisted engineering.
The subject is broad and changes every few months. The repository needs a scope that one maintainer can keep correct and
that matches what developers do at work.

## Decision Drivers

- Learners are software developers, not data scientists.
- Concepts should outlive specific models and tools.
- Realistic upkeep for one maintainer.
- Interview relevance: retrieval, agents, evaluation, and security.

## Considered Options

1. Building software with models, in five topics, with evaluation second.
2. The same scope with evaluation as the last topic.
3. A broader scope that includes machine learning basics and training.

## Decision Outcome

Chosen option: **1**.

| Topic | First milestone | Later |
| --- | --- | --- |
| `01-model-apis` | `00`–`02` | `03` caching, routing, and cost control |
| `02-evaluation` | `00`–`02` | `03` tracing and evaluation in production |
| `03-retrieval` | `00`–`02` | `03` reranking and document updates; `04` retrieval trade-offs at scale |
| `04-agents-and-tools` | `00`–`02` and the guided project | `03` agent frameworks compared, remote MCP servers with authorization |
| `05-ai-assisted-engineering` | `00`–`02` | `03` team policies and measuring the effect |

- **Evaluation comes second**, so every later retrieval and agent lesson can end with a score instead of an impression.
- **No agent framework in levels `00`–`02`.** Learners write the loop first; level `03` compares frameworks.
- **Retrieval uses PostgreSQL with pgvector.** Learners already know PostgreSQL from `lele-docker`, and one database
  holds both the data and the vectors.
- **AI-assisted engineering is tool-neutral.** Its review lessons ship with prepared changes, so they need no coding agent.
- **Security is taught where the risk appears**, following the
  [OWASP Top 10 for LLM Applications 2026](https://cloudsecurityalliance.org/blog/2026/10/21/the-owasp-top-10-for-llm-applications-2026-what-changed-and-why-it-matters).
- **`models/` is the one addition to the layout convention**, like `emulator/` in `lele-aws`: profiles, pinned versions,
  and the model check.
- Fine-tuning a small model may become a level `04` subject. Training from scratch, GPU infrastructure, and image, audio,
  and video models are out of scope.

### Consequences

- Good, because plain code and measurement stay useful when models change.
- Bad, because learners who look for a specific framework do not find it before level `03`.
- Bad, because this subject needs more upkeep than the others. Model names and versions stay in `models/`, reviewed quarterly.
