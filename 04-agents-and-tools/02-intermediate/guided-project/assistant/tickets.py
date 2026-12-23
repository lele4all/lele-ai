"""Ticket drafts and the decision of a person. Only `decide` creates a ticket, and it is not a tool."""

HOURS_TO_DECIDE = 72
MOST_WAITING = 50


class TooManyDrafts(Exception):
    """The staff could not read them all."""


def add_draft(connection, question, subject, summary):
    waiting = connection.execute("SELECT count(*) FROM drafts WHERE status = 'waiting'").fetchone()[0]
    if waiting >= MOST_WAITING:
        raise TooManyDrafts
    row = connection.execute(
        "INSERT INTO drafts (question, subject, summary) VALUES (%s, %s, %s) RETURNING id", (question, subject, summary)
    )
    return row.fetchone()[0]


def waiting(connection):
    return connection.execute(
        "SELECT id, question, subject, summary, created_at FROM drafts WHERE status = 'waiting' ORDER BY id"
    ).fetchall()


def decide(connection, draft_id, approve, person):
    """Decide once. Return the ticket id, None for a rejected draft, or raise LookupError when there is nothing to decide."""
    with connection.transaction():
        # One statement checks and changes the status, so two people who press the button together cannot both win.
        draft = connection.execute(
            """
            UPDATE drafts SET status = %s, decided_by = %s, decided_at = now()
            WHERE id = %s AND status = 'waiting' AND created_at > now() - make_interval(hours => %s)
            RETURNING subject, summary
            """,
            ("approved" if approve else "rejected", person, draft_id, HOURS_TO_DECIDE),
        ).fetchone()
        if draft is None:
            raise LookupError(draft_id)
        if not approve:
            return None
        ticket = connection.execute(
            "INSERT INTO tickets (draft_id, subject, summary) VALUES (%s, %s, %s) RETURNING id", (draft_id, *draft)
        )
        return ticket.fetchone()[0]
