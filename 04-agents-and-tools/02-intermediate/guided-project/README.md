# Guided project: the LeLe Shop assistant

Build an assistant that answers customers from the live catalog and the policies of the shop, and that can ask for a support ticket but never open
one. It uses everything from this repository: model calls, evaluation, retrieval, and agents.

## Problem statement

The support team of the LeLe Shop answers the same questions every day. It wants an assistant, with these conditions:

- prices come from the catalog service, and rules come from the policy documents, never from the memory of the model;
- when the assistant does not know, it says so;
- a customer who needs a person can get a ticket, and a person of the shop decides about each one;
- a customer who tries to trick the assistant gets nothing that another customer could not get;
- everybody can see, with a number, if a change made the assistant better or worse.

The catalog must not change. It is the service that you know from
[`lele-docker`](https://github.com/lele4all/lele-docker/tree/main/04-docker-compose/02-intermediate/guided-project), used by version and digest.

## What you will build

| Part | Contents |
| --- | --- |
| [`compose.yaml`](compose.yaml) | The catalog, its database, the MCP server, and the database of the assistant |
| [`catalog-mcp/`](catalog-mcp/server.py) | An MCP server with two tools that read the catalog |
| [`assistant/`](assistant/main.py) | The service: search, agent loop, ticket drafts, and the HTTP API |
| [`golden-questions.jsonl`](golden-questions.jsonl), [`measure.py`](measure.py) | 12 questions, and the score |
| [`tests/`](tests/test_project.py) | 20 tests with the real containers and without a model |

## Prerequisites

- The lessons of [levels 01 and 02](../README.md), and [`03-retrieval`](../../../03-retrieval/README.md).
- Python 3.11 or newer, Docker with Compose, and about 2 GB of free disk for the images.
- About 4 GB of free memory: the model needs 2.5 GB, and the four containers used about 250 MB together. Read
  [the memory advice](../../../models/README.md#memory). The complete set was measured only in a Linux container, not on Windows with WSL2.

## Steps

| # | Step | Time |
| --- | --- | --- |
| 1 | [Start the shop, and store the policies](steps/01-start-the-shop.md) | 1 h |
| 2 | [Offer the catalog to a model](steps/02-the-catalog-over-mcp.md) | 1 h |
| 3 | [Answer questions](steps/03-answer-questions.md) | 1 h 30 min |
| 4 | [Tickets that a person approves](steps/04-tickets-with-approval.md) | 1 h |
| 5 | [Measure, repair, and protect it with tests](steps/05-measure-and-test.md) | 1 h 30 min |

The finished code is in this folder. To learn more, write each part yourself first, and then compare.

## How to run

With `models/start-ollama.sh` running in another terminal and the virtual environment loaded, from the root of the repository:

```bash
source models/ollama.sh
pip install -r models/requirements.txt -r 04-agents-and-tools/02-intermediate/guided-project/requirements.txt
cd 04-agents-and-tools/02-intermediate/guided-project
docker compose up -d --build --wait
source settings.sh
python -m assistant.policies
uvicorn assistant.main:app --port 8080
```

## Expected results

In another terminal:

```bash
curl -s localhost:8080/questions -H 'Content-Type: application/json' -d '{"question": "How much is the hoodie?"}'
```

```text
{"answer":"The LeLe hoodie costs 49.00 EUR.","sources":[],"draft_id":null,"tools":["find_products"],"stopped_by":"answer","steps":2,"tokens":1614}
```

- `python measure.py` ends with at least `total 9 of 12`. It takes about 3 minutes.
- `python -m unittest discover tests` passes in a few seconds, without the model.
- The API documentation that FastAPI generates is at `http://localhost:8080/docs`.

## Cleanup

Stop the assistant with Ctrl+C, and then:

```bash
docker compose down -v
```

This removes the containers and all their data. Nothing runs in the cloud, so there is no cost.

## Architecture

### Context

```mermaid
flowchart LR
    customer(["Customer<br/>[Person]"])
    staff(["Shop staff<br/>[Person]"])
    assistant["LeLe Shop assistant<br/>[Software system]<br/>Answers questions, and drafts tickets"]
    catalog["Catalog service<br/>[Software system]<br/>Image from lele-docker"]
    model["Model server<br/>[External system]<br/>Ollama, or a hosted provider"]
    customer -- "asks" --> assistant
    staff -- "approves or rejects drafts" --> assistant
    assistant -- "reads products" --> catalog
    assistant -- "Chat Completions, embeddings" --> model
```

### Containers

```mermaid
flowchart LR
    customer(["Customer"])
    staff(["Shop staff"])
    model["Model server<br/>[Ollama, 127.0.0.1:11434]"]
    subgraph host ["Process on your computer"]
        api["Assistant service<br/>[Python, FastAPI, 127.0.0.1:8080]<br/>Agent loop, search, approval"]
    end
    subgraph docker ["Docker Compose"]
        mcp["catalog-mcp<br/>[Python, MCP over HTTP, 127.0.0.1:8001]<br/>Two tools that read"]
        catalog["catalog<br/>[FastAPI, no published port]"]
        cdb[("catalog-db<br/>[PostgreSQL]")]
        adb[("assistant-db<br/>[PostgreSQL, pgvector, 127.0.0.1:5434]<br/>Passages, drafts, tickets")]
    end
    customer -- "POST /questions" --> api
    staff -- "GET /drafts, POST /drafts/id/decision<br/>with the staff key" --> api
    api --> model
    api -- "MCP" --> mcp
    mcp -- "GET /products" --> catalog
    catalog --> cdb
    api -- "SQL" --> adb
```

### One question

```mermaid
sequenceDiagram
    participant C as Customer
    participant A as Assistant service
    participant M as Model
    participant S as catalog-mcp
    participant D as assistant-db
    C->>A: How much is the mug, and how long is its warranty?
    A->>M: question and four tools
    M-->>A: find_products(mug)
    A->>S: find_products(mug)
    S-->>A: LeLe mug, 12.90 EUR
    A->>M: result
    M-->>A: search_policies(...)
    A->>D: search by meaning and by words
    D-->>A: passages
    A->>M: result
    M-->>A: answer
    A->>A: is every number in a result?
    A-->>C: answer and sources
```

## Engineering Decisions

| Problem | Decision | Alternatives | Trade-offs and reasons |
| --- | --- | --- | --- |
| Where the assistant runs | A process on your computer, with the rest in containers | A container for the assistant too | Ollama listens only on `127.0.0.1`, and a container cannot reach it there. Opening Ollama to the network, to avoid one command, is a bad exchange. With a hosted model, put it in a container |
| Access to the catalog | An MCP server with two tools | Call the catalog from the assistant | Other applications can use the same tools, and the catalog can create products while the MCP server cannot. It costs one more process |
| Two sources with prices | `products.md` is left out of the search | Search it too, and tell the model which one wins | The document says that the mug costs 12.50, and the catalog says 12.90. One fact needs one source, and a rule in the prompt is not certain |
| Tickets | The model writes a draft, and an endpoint with a key creates the ticket | A `confirmed` argument, or a confirmation in the chat | The model has no path to the ticket. A person has to look every day |
| Ticket messages | Written by the code | Written by the model | The model said "I have opened a support ticket", which was false |
| Invented numbers | The code looks for each number of the answer in the results | A second model as a judge | Cheap, and always the same. It does not find invented words, or a true number in a false sentence |
| Several customers | One question at a time, and then `503` | A queue, or parallel requests | A local model has memory for one. An error after 20 seconds is better than a wait without an end |
| A new MCP connection for each question | Connect, use, close | One connection for the life of the service | Simple, and a restart of the MCP server does no harm. It costs a few milliseconds |

### Limitations and future improvements

- **The staff key is shared.** The name in a decision is what the person typed. Real accounts come before real use.
- **No customer accounts**, so the assistant knows nothing about orders. If you add them, the customer comes from the login, never from the model.
- **No limit for each customer.** One person can fill the 50 waiting drafts. That needs a limit in front of the service.
- **No conversation.** Each question starts from zero.
- **Twelve golden questions are few**, and the repairs of step 5 were made while looking at them. Collect real questions, and keep some that you
  never look at.
- **The answers can still be wrong.** The assistant is for questions where a wrong answer is annoying, and not dangerous.

## Interview Talking Points

1. **"I assumed that the model would be persuaded."** It can read, and it can write a draft. A test plays a model that obeys the attacker, and checks that
   no ticket exists afterwards.
2. **"I measured, and the first version was worse than it looked."** My first grade said 10 of 12. Then I read the answers: "Yes, we ship to
   Germany" had passed. I repaired the grade first, and then the assistant.
3. **"I moved facts from the model to the code."** Sources, the state of a ticket, and the check of numbers are code, because the code knows them.
4. **"One fact, one source."** Two sources had different prices for the same mug. I removed one from the search, and did not ask the model to choose.
5. **"I know what it does not solve."** Shared key, no accounts, one question at a time. Each one is in the list above, with what comes next.

Likely follow-ups: Why not a framework? (The loop is short, and I wanted to see every message. For storage of long runs or many agents, I would compare
them.) How do you change the model? (A profile with an address, a key, and a name, and the golden questions decide.) What do you watch in
production? (Why runs stop, tokens for each question, rejected drafts, and how often the check finds invented numbers.)
