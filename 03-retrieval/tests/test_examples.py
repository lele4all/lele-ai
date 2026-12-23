"""Tests of the lesson code. They need no model and no internet. The search tests need the database, and use one of their own:

    docker compose -f 03-retrieval/compose.yaml up -d --wait
    source 03-retrieval/database.sh
    python3 -m unittest discover 03-retrieval/tests
"""

import json
import os
import sys
import unittest
from pathlib import Path

import psycopg

TOPIC = Path(__file__).parents[1]
EXAMPLES = TOPIC / "examples"
CHALLENGE = TOPIC / "02-intermediate" / "challenges" / "policy-search"
SOLUTION = TOPIC / "02-intermediate" / "solutions" / "policy-search"

# connection.py reads the profile when it is imported. Nothing listens at this address, so a forgotten fake fails at once.
os.environ.update(
    LLM_BASE_URL="http://127.0.0.1:9/v1", LLM_API_KEY="fake", LLM_MODEL="fake", LLM_EMBEDDING_MODEL="fake", LLM_REASONING_EFFORT="none"
)
sys.path[:0] = [str(EXAMPLES), str(CHALLENGE), str(SOLUTION)]

import ask  # noqa: E402
import check  # noqa: E402
import chunks  # noqa: E402
import evidence  # noqa: E402
import measure  # noqa: E402
import measure_answers  # noqa: E402
import policy_search  # noqa: E402
import search  # noqa: E402
import similarity  # noqa: E402
import store  # noqa: E402


def hit(id_, content="", score=0.0):
    return search.Hit(id_, content, score)


HITS = [hit("shipping#countries", "Shipping: Countries\nThe shop ships to Brazil and Portugal only."), hit("orders#gifts", "Gifts")]


class Files(unittest.TestCase):
    def test_the_connection_is_the_same_as_in_the_first_topic(self):
        first = TOPIC.parent / "01-model-apis" / "01-beginner" / "examples" / "connection.py"
        self.assertEqual((EXAMPLES / "connection.py").read_text(), first.read_text())

    def test_every_evidence_is_in_exactly_one_section(self):
        texts = [" ".join(chunk.text.split()) for chunk in chunks.split_all("section")]
        for question in measure.load_questions():
            if question["kind"] != "unknown":
                with self.subTest(question["id"]):
                    self.assertEqual(sum(question["evidence"] in text for text in texts), 1)

    def test_every_expected_chunk_of_the_challenge_exists(self):
        ids = {chunk.id for chunk in chunks.split_all("section")}
        for line in (CHALLENGE / "held-out.jsonl").read_text().splitlines():
            self.assertIn(json.loads(line)["expected"], ids)


class Chunks(unittest.TestCase):
    def test_a_section_keeps_its_title_and_heading(self):
        found = list(chunks.by_section("a", "# Title\n\n## One\n\nFirst.\n\n## Two (X-1)\n\nSecond.\n"))
        self.assertEqual([(c.id, c.text) for c in found], [("a#one", "Title: One\nFirst."), ("a#two-x-1", "Title: Two (X-1)\nSecond.")])

    def test_chunks_by_size_lose_nothing(self):
        self.assertEqual([c.text for c in chunks.by_size("a", "abcdefg", 3)], ["abc", "def", "g"])

    def test_ids_are_unique(self):
        for strategy in chunks.STRATEGIES:
            ids = [chunk.id for chunk in chunks.split_all(strategy)]
            self.assertEqual(len(ids), len(set(ids)))


class Measures(unittest.TestCase):
    def test_cosine(self):
        self.assertAlmostEqual(similarity.cosine([1, 0], [2, 0]), 1)
        self.assertAlmostEqual(similarity.cosine([1, 0], [0, 3]), 0)

    def test_position_ignores_line_breaks(self):
        self.assertEqual(measure.position([hit("a", "x"), hit("b", "one\ntwo")], "one two"), 2)
        self.assertIsNone(measure.position([hit("a", "x")], "one two"))

    def test_recall_and_mrr(self):
        self.assertEqual(measure.summary([1, 2, None, None]), (0.5, 0.375))

    def test_grades_say_whose_fault_it_is(self):
        question = {"kind": "code", "evidence": "Brazil and Portugal only", "answer": ["brazil|portugal"]}
        grade = measure_answers.grade
        self.assertEqual(grade(question, HITS, "To Brazil."), "correct")
        self.assertEqual(grade(question, HITS, "To Spain."), "WRONG")
        self.assertEqual(grade(question, HITS, ask.DONT_KNOW), "refused too much")
        self.assertEqual(grade(question, [], ask.DONT_KNOW), "not found, refused")
        self.assertEqual(grade({"kind": "unknown"}, HITS, "Yes!"), "NOT REFUSED")


class Merge(unittest.TestCase):
    def test_a_chunk_in_both_lists_wins(self):
        merged = search.merge([[hit("a"), hit("b")], [hit("c"), hit("b")]], 3)
        self.assertEqual([h.id for h in merged], ["b", "a", "c"])


class Answers(unittest.TestCase):
    def test_citations_become_chunk_ids(self):
        self.assertEqual(ask.citations("Only there [1].", HITS), ["shipping#countries"])
        self.assertEqual(ask.citations("Both [2, 1].", HITS), ["shipping#countries", "orders#gifts"])

    def test_an_invented_source_is_not_shown(self):
        for text in ("To Spain [7].", "To Spain [0].", "To Spain."):
            with self.subTest(text):
                self.assertEqual(ask.answer("Spain?", HITS, lambda messages, reply=text: reply), (ask.DONT_KNOW, []))

    def test_a_quote_must_be_in_the_sources(self):
        def reply(quote, answer="Only Brazil and Portugal."):
            return evidence.answer("Where?", HITS, lambda messages, **more: json.dumps({"quote": quote, "answer": answer}))

        self.assertEqual(reply("the shop ships to Brazil and Portugal only"), ("Only Brazil and Portugal.", ["shipping#countries"]))
        for quote in ("The shop ships to Spain.", "Brazil", None):
            with self.subTest(quote):
                self.assertEqual(reply(quote), (ask.DONT_KNOW, []))

    def test_an_unusable_reply_is_a_refusal(self):
        self.assertEqual(evidence.answer("Where?", HITS, lambda messages, **more: "Sure!"), (ask.DONT_KNOW, []))


class Challenge(unittest.TestCase):
    def test_each_kind_has_its_own_minimum(self):
        self.assertTrue(check.passes({"same_words": 6, "other_words": 5, "code": 6}))
        self.assertFalse(check.passes({"same_words": 6, "other_words": 6, "code": 5}))


def fake_vector(position):
    return [1.0 if n == position else 0.0 for n in range(store.DIMENSIONS)]


@unittest.skipUnless("DATABASE_URL" in os.environ, "needs the database: source 03-retrieval/database.sh")
class Database(unittest.TestCase):
    """A database of its own, so that the tests never touch the chunks you stored."""

    NAME = "lesson_tests"

    @classmethod
    def administer(cls, *statements):
        with psycopg.connect(os.environ["DATABASE_URL"], autocommit=True) as connection:
            for statement in statements:
                connection.execute(statement)

    @classmethod
    def setUpClass(cls):
        cls.administer(f"DROP DATABASE IF EXISTS {cls.NAME}", f"CREATE DATABASE {cls.NAME}")
        cls.connection = psycopg.connect(os.environ["DATABASE_URL"], dbname=cls.NAME)
        cls.stored = chunks.split_all("section")
        store.store(cls.connection, cls.stored, [fake_vector(n) for n in range(len(cls.stored))])

    @classmethod
    def tearDownClass(cls):
        cls.connection.close()
        cls.administer(f"DROP DATABASE {cls.NAME}")

    def test_vector_search_returns_the_nearest_chunk_first(self):
        found = search.vector_search(self.connection, "", fake_vector(4), 3)
        self.assertEqual((found[0].id, round(found[0].score, 3), len(found)), (self.stored[4].id, 1.0, 3))

    def test_keyword_search_finds_exact_codes(self):
        found = search.keyword_search(self.connection, "What does PAY-204 mean?", None, 1)
        self.assertEqual(found[0].id, "error-codes#error-pay-204")

    def test_keyword_search_accepts_any_text(self):
        for text in ("", "the", "it's & | ! ( ) :*", "'; DROP TABLE chunks; --"):
            with self.subTest(text):
                search.keyword_search(self.connection, text, None, 3)
        self.assertEqual(self.connection.execute("SELECT count(*) FROM chunks").fetchone()[0], len(self.stored))

    def test_the_solution_finds_only_the_exact_code(self):
        self.assertEqual(policy_search.with_code(self.connection, ["SHP-017"], 3), ["error-codes#error-shp-017"])
        self.assertEqual(policy_search.with_code(self.connection, ["PAY-20"], 3), [])


if __name__ == "__main__":
    unittest.main()
