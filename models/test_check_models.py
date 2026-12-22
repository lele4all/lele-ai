"""Tests for the grading rules in check-models.py. They call no model. Run: python3 -m unittest discover models"""

import importlib.util
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

spec = importlib.util.spec_from_file_location("check_models", Path(__file__).with_name("check-models.py"))
check = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check)

TASKS = json.loads(Path(__file__).with_name("tasks.json").read_text())


def reply(content=None, *calls):
    tool_calls = [SimpleNamespace(function=SimpleNamespace(name=n, arguments=a)) for n, a in calls]
    return SimpleNamespace(content=content, tool_calls=tool_calls)


def perfect(task):
    expected = task["expected"]
    if task["kind"] == "structured":
        return reply(json.dumps(expected))
    if task["kind"] == "tool":
        if expected["tool"] is None:
            return reply("Hello!")
        return reply(None, (expected["tool"], json.dumps(expected["arguments"])))
    return reply(" ".join(expected["contains"]))


class GradeTest(unittest.TestCase):
    def grade(self, task_id, message):
        return check.grade(next(t for t in TASKS if t["id"] == task_id), message)

    def test_there_are_forty_tasks_with_unique_ids(self):
        self.assertEqual(len({t["id"] for t in TASKS}), 40)

    def test_a_perfect_reply_passes_every_task(self):
        for task in TASKS:
            with self.subTest(task["id"]):
                self.assertTrue(check.grade(task, perfect(task)))

    def test_an_empty_reply_fails_every_task(self):
        for task in TASKS:
            with self.subTest(task["id"]):
                self.assertFalse(check.grade(task, reply("")))

    def test_prices_compare_as_numbers(self):
        self.assertTrue(self.grade("extract-order-01", reply('{"product":"LeLe mug","quantity":3,"unit_price":"12.9"}')))
        self.assertFalse(self.grade("extract-order-01", reply('{"product":"LeLe mug","quantity":3,"unit_price":"R$"}')))

    def test_extra_fields_fail(self):
        self.assertFalse(self.grade("classify-ticket-01", reply('{"category":"damaged","why":"hole"}')))

    def test_a_needless_or_wrong_tool_call_fails(self):
        self.assertFalse(self.grade("choose-tool-13", reply("Hi", ("list_products", "{}"))))
        self.assertFalse(self.grade("choose-tool-01", reply(None, ("get_product", '{"product_id": 3}'))))

    def test_inventing_an_answer_fails_when_the_text_has_none(self):
        self.assertFalse(self.grade("answer-from-text-09", reply("Yes, we sell gift cards.")))

    def test_not_found_fails_when_the_text_has_the_answer(self):
        self.assertFalse(self.grade("answer-from-text-01", reply("NOT_FOUND")))
        self.assertFalse(self.grade("answer-from-text-07", reply("NOT_FOUND")))


if __name__ == "__main__":
    unittest.main()
