"""Tests of the lesson code. They need Docker, but no model and no internet after the image is there.

    python3 -m unittest discover 05-ai-assisted-engineering/tests
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOPIC = Path(__file__).parents[1]
REPOSITORY = TOPIC.parent
EXAMPLES = TOPIC / "examples"
EXERCISES = TOPIC / "02-intermediate" / "exercises"
CHALLENGE = TOPIC / "02-intermediate" / "challenges" / "loyalty-points"
SOLUTION = TOPIC / "02-intermediate" / "solutions" / "loyalty-points"

os.environ.update(LLM_BASE_URL="http://127.0.0.1:9/v1", LLM_API_KEY="fake", LLM_MODEL="fake", LLM_REASONING_EFFORT="none")
sys.path[:0] = [str(EXAMPLES), str(CHALLENGE)]

import access  # noqa: E402
import check  # noqa: E402
import check_agents_file  # noqa: E402
import compare_tasks  # noqa: E402
import mutate  # noqa: E402
import sandbox  # noqa: E402

GOOD = (EXAMPLES / "coupons" / "coupons.py").read_text()


class Access(unittest.TestCase):
    def test_reports_names_and_never_values(self):
        with tempfile.TemporaryDirectory() as home:
            Path(home, ".aws").mkdir()
            report = access.report(Path(home), {"MY_API_KEY": "do-not-print-me", "LANG": "C"}, online=False)
        self.assertEqual(dict(report)["places with credentials"], ".aws")
        self.assertEqual(dict(report)["variables with a secret name"], "1")
        self.assertNotIn("do-not-print-me", str(report))


class Sandbox(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run(["docker", "pull", "--quiet", sandbox.IMAGE], check=True, capture_output=True, timeout=300)

    def test_nothing_to_steal_and_no_way_out(self):
        output = sandbox.run("", script="access.py", seconds=60).stdout
        for line in ("user +10001", "credentials +none", "secret name +0", "this folder +no", "internet +no"):
            self.assertRegex(output, line)

    def test_accepts_a_right_candidate(self):
        self.assertEqual(sandbox.problems(GOOD, compare_tasks.NAMES), dict.fromkeys(compare_tasks.NAMES))

    def test_the_attempt_of_the_model_fails_one_check(self):
        found = sandbox.problems((EXERCISES / "model-attempt" / "coupons.py").read_text(), compare_tasks.NAMES)
        self.assertEqual([name for name, why in found.items() if why], ["refused after the last day"])

    def test_code_that_exits_or_prints_does_not_pass(self):
        for code in ("raise SystemExit(0)", "import os; print('{}', flush=True); os._exit(0)", "not python"):
            with self.subTest(code):
                self.assertTrue(all(sandbox.problems(code, compare_tasks.NAMES).values()))


class Tasks(unittest.TestCase):
    def test_takes_the_code_out_of_the_reply(self):
        self.assertEqual(compare_tasks.code_of("Sure!\n```python\nx = 1\n```\nDone."), "x = 1\n")
        self.assertEqual(compare_tasks.code_of("x = 1"), "x = 1")

    def test_an_attempt_returns_only_what_failed(self):
        def send(messages, seed):
            self.assertIn("the task", messages[0]["content"])
            return "```python\npass\n```"

        code, found = compare_tasks.attempt("the task", 1, send, lambda code, names: {"a": None, "b": "wrong"})
        self.assertEqual((code, found), ("pass\n", {"b": "wrong"}))

    def test_every_task_exists(self):
        for version in compare_tasks.VERSIONS:
            self.assertIn("apply_coupon(total, coupon, today)", (compare_tasks.TASKS / f"{version}.txt").read_text())


class AgentsFile(unittest.TestCase):
    def test_the_old_file_has_problems_and_the_others_have_none(self):
        shop = EXAMPLES / "agents-file" / "shop"
        self.assertEqual(len(check_agents_file.check((EXAMPLES / "agents-file" / "before.md").read_text(), shop)), 11)
        exercise = TOPIC / "01-beginner" / "exercises" / "coupons-agents-file" / "AGENTS.md"
        for file, root in ((shop / "AGENTS.md", shop), (exercise, EXAMPLES / "coupons"), (REPOSITORY / "AGENTS.md", REPOSITORY)):
            with self.subTest(file):
                self.assertEqual(check_agents_file.check(file.read_text(), root), [])


class Mutate(unittest.TestCase):
    def left(self, module, tests):
        total, alive = mutate.survivors(module, tests)
        return total, len(alive), alive

    def test_weak_and_strong_tests(self):
        coupons = EXAMPLES / "coupons"
        self.assertEqual(self.left(coupons / "coupons.py", coupons / "weak_tests.py")[:2], (11, 7))
        total, left, alive = self.left(coupons / "coupons.py", coupons / "strong_tests.py")
        self.assertEqual((total, left), (11, 1))
        self.assertIn("0.10", alive[0])

    def test_the_change_of_the_lesson_and_the_solution(self):
        after = EXAMPLES / "review" / "after"
        self.assertEqual(self.left(after / "shipping.py", after / "test_shipping.py")[:2], (6, 1))
        right = EXERCISES / "shipping"
        self.assertEqual(self.left(right / "shipping.py", right / "test_shipping.py")[:2], (9, 0))


class Review(unittest.TestCase):
    def test_the_old_tests_refuse_the_change(self):
        new = (EXAMPLES / "review" / "after" / "shipping.py").read_text()
        old_tests = (EXAMPLES / "review" / "before" / "test_shipping.py").read_text()
        self.assertFalse(mutate.passes("shipping.py", new, old_tests))

    def test_the_weak_tests_find_the_defect_of_the_model(self):
        attempt = (EXERCISES / "model-attempt" / "coupons.py").read_text()
        self.assertFalse(mutate.passes("coupons.py", attempt, (EXAMPLES / "coupons" / "weak_tests.py").read_text()))


class Challenge(unittest.TestCase):
    def test_the_solution_finds_every_defect(self):
        self.assertEqual(check.grade(SOLUTION / "test_review.py"), ("pass", [1, 2, 3, 4, 5, 6]))

    def test_the_tests_of_the_pull_request_find_none(self):
        self.assertEqual(check.grade(CHALLENGE / "pull-request" / "test_points.py"), ("pass", []))

    def test_the_pull_request_has_all_the_defects(self):
        command = [sys.executable, "-B", "-m", "unittest", "test_review"]
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "points.py").write_text((CHALLENGE / "pull-request" / "points.py").read_text())
            Path(folder, "test_review.py").write_text((SOLUTION / "test_review.py").read_text())
            done = subprocess.run(command, cwd=folder, capture_output=True, text=True)
        failed = {line.split()[1] for line in done.stderr.splitlines() if line.startswith("FAIL:")}
        self.assertEqual(len(failed), 6)

    def test_tests_that_do_not_run_get_no_points(self):
        with tempfile.NamedTemporaryFile("w", suffix=".py") as empty:
            self.assertEqual(check.grade(empty.name), ("error", []))


class Repository(unittest.TestCase):
    def test_connection_is_the_same_as_in_topic_01(self):
        original = (REPOSITORY / "01-model-apis" / "01-beginner" / "examples" / "connection.py").read_text()
        self.assertEqual((EXAMPLES / "connection.py").read_text(), original)


if __name__ == "__main__":
    unittest.main()
