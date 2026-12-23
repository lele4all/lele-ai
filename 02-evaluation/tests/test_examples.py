"""Tests of the lesson code. They use fakes and recorded answers, so they need no model, no key, and no internet.

    python3 -m unittest discover 02-evaluation/tests
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOPIC = Path(__file__).parents[1]
EXAMPLES = TOPIC / "examples"
SOLUTION = TOPIC / "02-intermediate" / "solutions" / "ticket-prompts"

# connection.py reads the profile when it is imported. Nothing listens at this address, so a forgotten fake fails at once.
os.environ.update(LLM_BASE_URL="http://127.0.0.1:9/v1", LLM_API_KEY="fake", LLM_MODEL="fake", LLM_REASONING_EFFORT="none")
sys.path[:0] = [str(EXAMPLES), str(SOLUTION)]

import assistant  # noqa: E402
import checks  # noqa: E402
import classify  # noqa: E402
import compare  # noqa: E402
import gate  # noqa: E402
import judge  # noqa: E402
import replay  # noqa: E402
import run_eval  # noqa: E402

DONT_KNOW = "I don't know. Please ask our support team."


def result(case_id, correct, kind="fact", run=1):
    return {"id": case_id, "kind": kind, "run": run, "correct": correct, "problems": [], "answer": ""}


class Files(unittest.TestCase):
    def test_the_connection_is_the_same_as_in_the_first_topic(self):
        first = TOPIC.parent / "01-model-apis" / "01-beginner" / "examples" / "connection.py"
        self.assertEqual((EXAMPLES / "connection.py").read_text(), first.read_text())

    def test_the_prerequisites_example_passes(self):
        folder = TOPIC / "00-prerequisites" / "examples"
        done = subprocess.run([sys.executable, "-m", "unittest"], cwd=folder, capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_datasets_have_unique_ids_and_balanced_groups(self):
        for rows, group, size in (
            (run_eval.load_cases(), "kind", 8),
            (classify.load_tickets(), "category", 10),
            ([json.loads(x) for x in (EXAMPLES / "judge_cases.jsonl").read_text().splitlines()], "supported", 12),
        ):
            self.assertEqual(len({r["id"] for r in rows}), len(rows))
            groups = [r[group] for r in rows]
            self.assertEqual({groups.count(g) for g in groups}, {size})


class Checks(unittest.TestCase):
    def test_numbers_are_compared_as_numbers(self):
        self.assertTrue(checks.contains("Free from 50.00.", ["50"]))
        self.assertFalse(checks.contains("Free from 150.", ["50"]))
        self.assertFalse(checks.contains("It costs 19.90.", ["9.90"]))

    def test_every_text_is_required_in_any_case(self):
        self.assertTrue(checks.contains("brazil and PORTUGAL", ["Brazil", "Portugal"]))
        self.assertFalse(checks.contains("Only Brazil", ["Brazil", "Portugal"]))

    def test_starts_with_compares_the_whole_word(self):
        self.assertTrue(checks.starts_with("No, you cannot.", "no"))
        self.assertFalse(checks.starts_with("Not after 30 days.", "no"))

    def test_grade_lists_every_problem(self):
        case = {"check": {"starts_with": "yes"}}
        self.assertEqual(checks.grade(case, "Yes, you can."), [])
        self.assertEqual(checks.grade(case, DONT_KNOW), ["does not start with 'yes'", "says it does not know"])
        self.assertEqual(checks.grade(case, "Yes " * 41), ["longer than 40 words"])
        self.assertEqual(checks.grade({"check": {"refuses": True}}, DONT_KNOW), [])


class Evaluation(unittest.TestCase):
    CASES = [{"id": "a", "kind": "fact", "question": "How many days?", "check": {"contains": ["30"]}}]

    def test_every_case_is_asked_in_every_run(self):
        answers = iter(["30 days", "60 days"])
        results = run_eval.evaluate(lambda question: next(answers), self.CASES, runs=2)
        self.assertEqual([r["correct"] for r in results], [True, False])
        self.assertEqual(run_eval.share(results), 0.5)
        self.assertIn("by run: 100%, 0%", run_eval.report(results))

    def test_regrade_uses_the_saved_answers(self):
        saved = [{**result("a", False), "answer": "30 days"}]
        self.assertTrue(run_eval.regrade(saved, self.CASES)[0]["correct"])


class Comparison(unittest.TestCase):
    def test_runs_of_one_case_count_once(self):
        shares = compare.share_by_case([result("a", True, run=1), result("a", False, run=2), result("b", True)])
        self.assertEqual(shares, {"a": 0.5, "b": 1.0})

    def test_a_large_difference_is_rarely_luck(self):
        self.assertLess(compare.luck([1] * 10), 0.01)

    def test_a_balanced_difference_is_always_as_likely_as_luck(self):
        self.assertEqual(compare.luck([1, -1]), 1.0)

    def test_different_cases_cannot_be_compared(self):
        with self.assertRaises(ValueError):
            compare.compare([result("a", True)], [result("b", True)])

    def test_better_and_worse_cases_are_listed(self):
        a, b = [result("x", True), result("y", False)], [result("x", False), result("y", True)]
        self.assertEqual({k: compare.compare(a, b)[k] for k in ("better", "worse")}, {"better": ["y"], "worse": ["x"]})


class Judge(unittest.TestCase):
    def verdict(self, content):
        reply = mock.Mock(choices=[mock.Mock(message=mock.Mock(content=content))])
        fake = mock.Mock()
        fake.chat.completions.create.return_value = reply
        with mock.patch.object(judge, "client", fake):
            return judge.judge("Question?", "Answer.")

    def test_verdicts(self):
        self.assertIs(self.verdict('{"supported": true}'), True)
        self.assertIs(self.verdict('{"supported": false}'), False)
        self.assertIsNone(self.verdict("Sure, it looks fine!"))
        self.assertIsNone(self.verdict(None))

    def test_an_unusable_verdict_is_not_an_acceptance(self):
        counts = judge.agreement([(True, None), (False, None), (True, True), (False, True)])
        self.assertEqual(counts, {"good, accepted": 1, "good, rejected": 1, "bad, rejected": 1, "bad, accepted": 1})


class AssistantWithoutAModel(unittest.TestCase):
    def test_the_policies_and_the_question_are_sent(self):
        sent = []
        assistant.answer("Do you ship to Spain?", "v2", send=lambda messages: sent.extend(messages) or "No.")
        self.assertIn("Brazil and Portugal only", sent[0]["content"])
        self.assertEqual(sent[1], {"role": "user", "content": "Do you ship to Spain?"})

    def test_an_empty_reply_gives_an_empty_answer(self):
        self.assertEqual(assistant.answer("Hello?", send=lambda messages: "  \n"), "")

    def test_recorded_answers_pass_the_checks(self):
        cases = {case["question"]: case for case in run_eval.load_cases()}
        for question in replay.QUESTIONS:
            with self.subTest(question):
                text = assistant.answer(question, "v2", send=replay.Replay())
                self.assertEqual(checks.grade(cases[question], text), [])

    def test_a_changed_prompt_has_no_recording(self):
        with self.assertRaisesRegex(LookupError, "run replay.py"):
            assistant.answer(replay.QUESTIONS[0], "v1", send=replay.Replay())


class Gate(unittest.TestCase):
    THRESHOLDS = {"minimum": {"all": 0.5, "fact": 1.0}, "must_pass": ["a"]}

    def test_a_good_evaluation_passes(self):
        self.assertEqual(gate.violations([result("a", True), result("b", False, "unknown")], self.THRESHOLDS), [])

    def test_each_rule_can_fail(self):
        self.assertEqual(
            gate.violations([result("a", False), result("b", False, "unknown")], self.THRESHOLDS),
            ["all: 0% is below 50%", "fact: 0% is below 100%", "a must always pass"],
        )

    def test_missing_results_fail(self):
        self.assertEqual(len(gate.violations([], self.THRESHOLDS)), 3)

    def test_the_command_returns_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "results.json"
            path.write_text(json.dumps({"results": [result("fact-01", False)]}))
            command = [sys.executable, EXAMPLES / "gate.py", path]
            done = subprocess.run(command, capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 1)
        self.assertIn("FAIL", done.stderr)


class Challenge(unittest.TestCase):
    def test_only_an_exact_category_is_accepted(self):
        tickets = [{"id": "t", "text": "Where is it?", "category": "delivery"}]
        replies = iter(["Delivery.", "payment", "delivery or payment"])
        results = classify.evaluate(lambda messages: next(replies), "prompt", tickets, runs=3)
        self.assertEqual([r["category"] for r in results], ["delivery", "payment", "invalid"])
        self.assertEqual(classify.mistakes(results), {"delivery -> payment": 1, "delivery -> invalid": 1})


if __name__ == "__main__":
    unittest.main()
