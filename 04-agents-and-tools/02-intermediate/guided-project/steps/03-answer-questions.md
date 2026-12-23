# Step 3 — Answer questions

**Goal:** `POST /questions` answers from the catalog and the policies, and says which passages it read.

## The pieces

| File | What it does |
| --- | --- |
| [`model.py`](../assistant/model.py) | The only file that knows the provider |
| [`agent.py`](../assistant/agent.py) | The loop of [level 01](../../../01-beginner/01-the-agent-loop.md), with its limits |
| [`main.py`](../assistant/main.py) | The HTTP API, and the tools that belong to this service |

The loop has three changes from the lesson:

1. **Each request to the model gets only the time that is left.** In the lesson, the last step could go far over the limit.
2. **The same call does not run twice.** The model gets an error that says so.
3. **Numbers are checked.** Step 5 explains it.

## What the reply contains

```python
class Reply(BaseModel):
    answer: str
    sources: list[str]
    draft_id: int | None
    tools: list[str]
    stopped_by: str
    steps: int
    tokens: int
```

Only `answer` comes from the model. `search_policies` fills `sources` when it runs, so a source in the reply was really read. It does not prove that the
answer follows from it.

## When something fails

Stop the MCP server and ask again: the customer gets `503` and "The assistant is not available now.", and the log has the details. An address or a
stack trace is not for customers.

The local model answers one question at a time. If a second customer waits more than 20 seconds, the reply is "The assistant is busy. Try again in a
minute."

## Check

Start the service, and use another terminal for the question:

```bash
uvicorn assistant.main:app --port 8080
```

```bash
curl -s localhost:8080/questions -H 'Content-Type: application/json' -d '{"question": "When do I get my cash back?"}'
```

An early version answered this, in 26 seconds:

```text
{"answer":"You get your cash back within 7 business days after the item reaches the warehouse.","sources":["refunds#when-the-money-arrives","shipping#nobody-at-home","error-codes#error-pay-110"],"draft_id":null,"tools":["search_policies"],"stopped_by":"answer","steps":2,"tokens":1699}
```

A search takes longer than a question about a price, because the embedding model and the chat model take turns in the memory.

Next: [Tickets that a person approves](04-tickets-with-approval.md)
