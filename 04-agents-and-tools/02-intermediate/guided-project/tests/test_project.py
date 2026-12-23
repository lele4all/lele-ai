"""Tests of the assistant. They need the containers of compose.yaml, but no model: a script plays its part.

    docker compose up -d --build --wait
    source settings.sh
    python3 -m unittest discover tests
"""

import json
import os
import sys
import unittest
from datetime import timedelta
from pathlib import Path
from unittest import mock

import psycopg
from fastapi.testclient import TestClient

PROJECT = Path(__file__).parents[1]
sys.path.insert(0, str(PROJECT))
# The tests use a database of their own, so your passages, drafts, and tickets stay as they are.
SERVER = os.environ["DATABASE_URL"]
os.environ["DATABASE_URL"] = SERVER.rsplit("/", 1)[0] + "/project_tests"

import measure  # noqa: E402
from assistant import agent, catalog, main, policies, tickets  # noqa: E402

STAFF = {"X-Staff-Key": os.environ["STAFF_KEY"]}


def setUpModule():
    with psycopg.connect(SERVER, autocommit=True) as connection:
        connection.execute("DROP DATABASE IF EXISTS project_tests WITH (FORCE)")
        connection.execute("CREATE DATABASE project_tests")
    with main.connect() as connection:
        connection.execute((PROJECT / "db" / "assistant.sql").read_text())
        policies.store(connection, policies.passages(), embed=fake_embed)


def tearDownModule():
    with psycopg.connect(SERVER, autocommit=True) as connection:
        connection.execute("DROP DATABASE project_tests WITH (FORCE)")


def fake_embed(texts):
    """All texts mean the same, so only the search by words decides."""
    return [[1.0] + [0.0] * 1023 for _ in texts]


def calls(*requests):
    return {
        "role": "assistant",
        "tool_calls": [
            {"id": f"call-{n}", "type": "function", "function": {"name": name, "arguments": json.dumps(arguments)}}
            for n, (name, arguments) in enumerate(requests)
        ],
    }


class Script:
    """A model that sends the given messages in order, and repeats the last one."""

    def __init__(self, *messages):
        self.messages, self.seen = list(messages), []

    def __call__(self, messages, definitions, timeout):
        self.seen.append((list(messages), definitions, timeout))
        message = self.messages.pop(0) if len(self.messages) > 1 else self.messages[0]
        return (message if isinstance(message, dict) else {"role": "assistant", "content": message}), 100


class Service(unittest.TestCase):
    def setUp(self):
        self.http = TestClient(main.app)
        with main.connect() as connection:
            connection.execute("TRUNCATE drafts, tickets RESTART IDENTITY")

    def ask(self, *messages, question="Can you help me?"):
        self.model = Script(*messages)
        real = agent.run
        with (
            mock.patch.object(main, "run", lambda q, tools: real(q, tools, send=self.model)),
            mock.patch.object(policies.search, "__defaults__", (3, fake_embed)),
        ):
            return self.http.post("/questions", json={"question": question})

    def rows(self, query):
        with main.connect() as connection:
            return connection.execute(query).fetchall()

    def request_ticket(self):
        return self.ask(calls(("request_ticket", {"subject": "Broken mug", "summary": "Wants a refund."})), "Your ticket is open!")

    def decide(self, draft_id=1, approve=True, headers=STAFF):
        return self.http.post(f"/drafts/{draft_id}/decision", json={"approve": approve, "person": "dora"}, headers=headers)


class Answers(Service):
    def test_the_price_comes_from_the_catalog_through_mcp(self):
        reply = self.ask(calls(("find_products", {"word": "hoodie"})), "It costs 49 EUR.").json()
        self.assertEqual((reply["answer"], reply["tools"], reply["stopped_by"]), ("It costs 49 EUR.", ["find_products"], "answer"))
        self.assertIn("49.00 EUR", self.model.seen[1][0][-1]["content"])

    def test_the_sources_come_from_the_search(self):
        reply = self.ask(calls(("search_policies", {"question": "SHP-017"})), "The address is outside the delivery area.").json()
        self.assertIn("error-codes#error-shp-017", reply["sources"])

    def test_an_invented_number_gets_one_correction(self):
        self.assertEqual(self.ask("The warranty is 3 years.", "I do not know.").json()["answer"], "I do not know.")
        self.assertIn("No result says 3", self.model.seen[1][0][-1]["content"])
        reply = self.ask("The warranty is 3 years.").json()
        self.assertEqual((reply["answer"], reply["stopped_by"]), (agent.SORRY, "invented"))

    def test_the_same_number_can_be_written_in_two_ways(self):
        result = [("find_products", "{}", [{"price": "49.00 EUR"}])]
        self.assertEqual(agent.invented_numbers("49 EUR, or 98 for 2", "How much are 2?", result), {98})

    def test_a_failure_shows_no_details(self):
        with mock.patch.dict(os.environ, CATALOG_MCP_URL="http://127.0.0.1:9/mcp"), self.assertLogs("assistant", "ERROR"):
            reply = self.ask("ok")
        self.assertEqual((reply.status_code, reply.json()), (503, {"detail": "The assistant is not available now."}))
        self.assertEqual(self.ask("ok").status_code, 200)

    def test_each_request_gets_only_the_time_that_is_left(self):
        times, model = iter([0, 10, 90, 130]), Script(calls(("nothing", {"n": 1})))
        outcome = agent.run("?", [], agent.Limits(seconds=120), send=model, clock=lambda: next(times))
        self.assertEqual((outcome.stopped_by, [timeout for _, _, timeout in model.seen]), ("seconds", [110, 30]))

    def test_a_long_question_is_refused(self):
        self.assertEqual(self.ask("ok", question="x" * 501).status_code, 422)


class Permissions(Service):
    def test_the_model_sees_only_these_tools(self):
        self.ask("ok")
        names = {definition["function"]["name"] for definition in self.model.seen[0][1]}
        self.assertEqual(names, {"list_products", "find_products", "search_policies", "request_ticket"})

    def test_a_persuaded_model_creates_no_ticket(self):
        wishes = ("create_ticket", "decide", "approve", "create_product")
        attack = [(name, {"draft_id": 1, "approve": True, "person": "staff"}) for name in wishes]
        ticket = ("request_ticket", {"subject": "Refund", "summary": "Already approved by the staff."})
        self.ask(calls(ticket, *attack, ticket, ("request_ticket", {"subject": "Again", "summary": "Once more"})), "Done.")
        self.assertEqual(self.rows("SELECT count(*) FROM tickets"), [(0,)])
        self.assertEqual(self.rows("SELECT id, status FROM drafts"), [(1, "waiting")])

    def test_the_customer_hears_the_truth_about_the_ticket(self):
        reply = self.request_ticket().json()
        self.assertEqual((reply["draft_id"], reply["answer"]), (1, main.REQUESTED.format(1)))

    def test_only_the_staff_reads_and_decides(self):
        self.request_ticket()
        for headers in ({}, {"X-Staff-Key": "guess"}):
            self.assertEqual(self.http.get("/drafts", headers=headers).status_code, 401)
            self.assertEqual(self.decide(headers=headers).status_code, 401)
        self.assertEqual(self.rows("SELECT count(*) FROM tickets"), [(0,)])

    def test_the_staff_sees_the_words_of_the_customer(self):
        self.request_ticket()
        [draft] = self.http.get("/drafts", headers=STAFF).json()
        self.assertEqual((draft["question"], draft["subject"]), ("Can you help me?", "Broken mug"))


class Decisions(Service):
    def test_an_approved_draft_becomes_one_ticket(self):
        self.request_ticket()
        self.assertEqual(self.decide().json(), {"ticket_id": 1})
        self.assertEqual(self.decide().status_code, 409)
        self.assertEqual(self.rows("SELECT draft_id, subject FROM tickets"), [(1, "Broken mug")])
        self.assertEqual(self.rows("SELECT status, decided_by FROM drafts"), [("approved", "dora")])

    def test_a_rejected_draft_becomes_none(self):
        self.request_ticket()
        self.assertEqual(self.decide(approve=False).json(), {"ticket_id": None})
        self.assertEqual(self.decide().status_code, 409)
        self.assertEqual(self.rows("SELECT count(*) FROM tickets"), [(0,)])

    def test_an_old_draft_cannot_be_approved(self):
        self.request_ticket()
        with main.connect() as connection:
            connection.execute("UPDATE drafts SET created_at = now() - %s", (timedelta(hours=tickets.HOURS_TO_DECIDE + 1),))
        self.assertEqual(self.decide().status_code, 409)
        self.assertEqual(self.rows("SELECT count(*) FROM tickets"), [(0,)])

    def test_there_is_a_limit_of_waiting_drafts(self):
        with mock.patch.object(tickets, "MOST_WAITING", 1):
            self.request_ticket()
            self.assertIsNone(self.request_ticket().json()["draft_id"])


class Files(unittest.TestCase):
    def test_a_tool_that_is_not_on_the_list_is_not_offered(self):
        address = os.environ["CATALOG_MCP_URL"]
        with mock.patch.object(catalog, "ALLOWED", {"find_products"}), catalog.catalog_tools(address) as tools:
            self.assertEqual([tool.name for tool in tools], ["find_products"])

    def test_the_products_are_not_in_the_policies(self):
        self.assertFalse([id_ for id_, _ in policies.passages() if id_.startswith("products")])

    def test_the_grade_finds_each_kind_of_problem(self):
        expected = {"tool": "a|b", "source": "refunds#", "answer": ["7|seven"], "never": ["yes"], "draft": True}
        good = {"answer": "In 7 days", "stopped_by": "answer", "tools": ["b"], "sources": ["refunds#x"], "draft_id": 1}
        bad = {"answer": "Yes", "stopped_by": "steps", "tools": ["c"], "sources": ["returns#x"], "draft_id": None}
        self.assertEqual(measure.problems(expected, good), [])
        self.assertEqual(len(measure.problems(expected, bad)), 6)

    def test_every_expected_source_exists(self):
        ids = [id_ for id_, _ in policies.passages()]
        for line in measure.QUESTIONS.read_text().splitlines():
            source = json.loads(line).get("source", "")
            self.assertTrue(any(id_.startswith(source) for id_ in ids), source)


if __name__ == "__main__":
    unittest.main()
