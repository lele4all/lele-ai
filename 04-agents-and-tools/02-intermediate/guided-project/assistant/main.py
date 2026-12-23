"""The assistant as a web service.

    uvicorn assistant.main:app --port 8080
"""

import logging
import os
import secrets
import threading
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

from assistant import policies, tickets
from assistant.agent import Arguments, Tool, ToolError, run
from assistant.catalog import catalog_tools

logging.basicConfig(format="%(levelname)s: %(name)s: %(message)s")
log = logging.getLogger("assistant")
log.setLevel(logging.INFO)
app = FastAPI(title="LeLe Shop assistant")
# The model answers one question at a time, so a second customer waits a little and then hears that we are busy.
turn = threading.Semaphore(1)
SECONDS_TO_WAIT = 20
REQUESTED = "I sent your request to our team, with the number {}. A person will read it and decide if a ticket is opened."


class SearchArguments(Arguments):
    question: str = Field(description="What the customer wants to know, as a short question", max_length=300)


class TicketArguments(Arguments):
    subject: str = Field(description="The problem in a few words", min_length=3, max_length=80)
    summary: str = Field(description="What the customer needs, in one or two sentences", min_length=3, max_length=500)


def own_tools(connection, question, sources, drafts):
    """The tools that live in this service. They fill `sources` and `drafts`, so the reply does not depend on the model."""

    def search(arguments):
        # The model writes its own question, and sometimes a worse one. The words of the customer are searched too.
        found = dict(policies.search(connection, arguments.question, 2) + policies.search(connection, question, 2)).items()
        sources.extend(id_ for id_, _ in found if id_ not in sources)
        return {"policies": [text for _, text in found]}

    def request(arguments):
        if drafts:
            raise ToolError("There is already a ticket request in this conversation. It waits for approval.")
        try:
            drafts.append(tickets.add_draft(connection, question, arguments.subject, arguments.summary))
        except tickets.TooManyDrafts:
            raise ToolError("No more tickets can be requested now. Tell the customer to try again later.") from None
        return {"status": "waiting for a person of the shop to approve it. No ticket was created yet."}

    return [
        Tool("search_policies", "Search the policies of the shop.", SearchArguments, search),
        Tool("request_ticket", "Ask a person of the shop to open a support ticket.", TicketArguments, request),
    ]


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=500)


class Reply(BaseModel):
    answer: str
    sources: list[str]
    draft_id: int | None
    tools: list[str]
    stopped_by: str
    steps: int
    tokens: int


def connect():
    return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5, autocommit=True)


@app.post("/questions")
def ask(body: Question) -> Reply:
    if not turn.acquire(timeout=SECONDS_TO_WAIT):
        raise HTTPException(503, "The assistant is busy. Try again in a minute.")
    sources, drafts = [], []
    try:
        with connect() as connection, catalog_tools(os.environ["CATALOG_MCP_URL"]) as catalog:
            outcome = run(body.question, [*catalog, *own_tools(connection, body.question, sources, drafts)])
    except Exception:
        log.exception("the question failed")
        raise HTTPException(503, "The assistant is not available now.") from None
    finally:
        turn.release()
    log.info("stopped by %s after %s steps and %s tokens", outcome.stopped_by, outcome.steps, outcome.tokens)
    # What happens with a ticket is a fact that the code knows, so the code says it.
    return Reply(
        answer=REQUESTED.format(drafts[0]) if drafts else outcome.answer,
        sources=sources,
        draft_id=drafts[0] if drafts else None,
        tools=[name for name, _, _ in outcome.calls],
        stopped_by=outcome.stopped_by,
        steps=outcome.steps,
        tokens=outcome.tokens,
    )


def staff(x_staff_key: Annotated[str, Header()] = ""):
    if not secrets.compare_digest(x_staff_key.encode(), os.environ["STAFF_KEY"].encode()):
        raise HTTPException(401, "This is only for the shop staff.")


class Decision(BaseModel):
    approve: bool
    person: str = Field(min_length=1, max_length=50)


@app.get("/drafts", dependencies=[Depends(staff)])
def list_drafts():
    with connect() as connection:
        names = ("id", "question", "subject", "summary", "created_at")
        return [dict(zip(names, row, strict=True)) for row in tickets.waiting(connection)]


@app.post("/drafts/{draft_id}/decision", dependencies=[Depends(staff)])
def decide(draft_id: int, body: Decision):
    try:
        with connect() as connection:
            ticket = tickets.decide(connection, draft_id, body.approve, body.person)
    except LookupError:
        raise HTTPException(409, "This draft does not exist, is too old, or was already decided.") from None
    return {"ticket_id": ticket}
