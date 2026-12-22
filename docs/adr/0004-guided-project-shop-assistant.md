---
status: accepted
date: 2026-12-22
decision-makers: LeLe maintainer
---

# 0004 — Guided project: the LeLe Shop assistant

## Context and Problem Statement

The first milestone needs one guided project that combines model calls, evaluation, retrieval, and agents, inside the
shared e-commerce domain ([lele-playground ADR-0005](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0005-learning-content-structure.md)).

## Considered Options

1. An assistant that answers questions about products and policies, and drafts support tickets for approval.
2. A chatbot over a set of PDF files.
3. An agent that places and changes orders on its own.

## Decision Outcome

Chosen option: **1**, because it needs every topic of the milestone and shows a safe way to let a model act.

```mermaid
flowchart LR
    customer(["Customer<br/>[Person]"])
    staff(["Shop staff<br/>[Person]"])
    subgraph system ["LeLe Shop assistant"]
        api["Assistant service<br/>[Container: Python, FastAPI]<br/>Agent loop, retrieval, approval gate"]
        mcp["Catalog MCP server<br/>[Container: Python]<br/>Read-only catalog tools"]
        db[("Policies<br/>[Container: PostgreSQL, pgvector]")]
    end
    catalog["Catalog service<br/>[Software system]<br/>Image from lele-docker"]
    model["Model server<br/>[External system]<br/>Ollama, or a hosted provider"]
    customer -- "Asks questions" --> api
    staff -- "Approves ticket drafts" --> api
    api -- "Searches passages" --> db
    api -- "Calls tools" --> mcp
    mcp -- "HTTP/JSON" --> catalog
    api -- "Chat Completions" --> model
```

- It lives in `04-agents-and-tools/02-intermediate/guided-project/`.
- The catalog service comes from its published image, pinned by version and digest
  ([lele-playground ADR-0012](https://github.com/lele4all/lele-playground/blob/main/docs/adr/0012-sharing-application-images-between-repositories.md)).
- The model can read, but it cannot write: a ticket is only created after a person approves the draft.
- The agent loop has limits on steps and time.
- A set of golden questions scores every version of the assistant.

### Consequences

- Good, because the project answers common interview questions: measuring an AI feature, limiting an agent, changing providers.
- Bad, because it has several moving parts. The steps add one at a time.
