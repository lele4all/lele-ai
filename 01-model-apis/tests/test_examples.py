"""Tests of the lesson code. They use a fake server, so they need no model, no key, and no internet.

    python3 -m unittest discover 01-model-apis/tests
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from unittest import mock

from fake_model import FakeModel, text_reply, tool_reply

TOPIC = Path(__file__).parents[1]
BEGINNER = TOPIC / "01-beginner" / "examples"
INTERMEDIATE = TOPIC / "02-intermediate" / "examples"
CHALLENGE = TOPIC / "02-intermediate" / "challenges" / "order-intake"
SOLUTION = TOPIC / "02-intermediate" / "solutions" / "order-intake"

fake = FakeModel()
unittest.addModuleCleanup(fake.close)
# The examples read the profile when they are imported, so the fake profile comes first.
os.environ.update(fake.environment)
sys.path[:0] = [str(BEGINNER), str(INTERMEDIATE), str(CHALLENGE), str(SOLUTION)]

import check  # noqa: E402
import cost  # noqa: E402
import intake  # noqa: E402
import providers  # noqa: E402
import retries  # noqa: E402
import structured_output  # noqa: E402
import tool_calls  # noqa: E402


class Beginner(unittest.TestCase):
    def test_both_levels_share_the_same_connection_file(self):
        self.assertEqual((BEGINNER / "connection.py").read_text(), (INTERMEDIATE / "connection.py").read_text())

    def test_monthly_cost(self):
        price = {"input": 2.00, "output": 10.00}
        self.assertAlmostEqual(cost.monthly_cost(price, 30_000, 200, 100), 42.0)

    def test_scripts_run(self):
        for script in ("messages.py", "tokens.py", "variation.py"):
            with self.subTest(script=script):
                fake.prepare()
                done = subprocess.run(
                    [sys.executable, script], cwd=BEGINNER, capture_output=True, text=True, timeout=60, check=False
                )
                self.assertEqual(done.returncode, 0, done.stderr)

    def test_a_missing_profile_is_explained(self):
        environment = {k: v for k, v in os.environ.items() if not k.startswith("LLM_")}
        done = subprocess.run(
            [sys.executable, "messages.py"], cwd=BEGINNER, env=environment, capture_output=True, text=True, timeout=60,
            check=False,
        )
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("source models/ollama.sh", done.stderr)


class StructuredOutput(unittest.TestCase):
    def order(self, **values):
        return structured_output.Order(**values)

    def test_extract_reads_a_valid_reply(self):
        fake.prepare(text_reply('{"product": "LeLe mug", "quantity": 3}'))
        self.assertEqual(structured_output.extract("3 mugs"), self.order(product="LeLe mug", quantity=3))
        self.assertEqual(fake.requests[0]["response_format"]["type"], "json_schema")

    def test_extract_rejects_unusable_replies(self):
        for reply in (
            text_reply("Sure! Here is the order."),
            text_reply('{"product": "LeLe mug"}'),
            text_reply('{"product": "LeLe mug", "quantity": 1, "price": "0.01"}'),
            text_reply('{"product": "LeLe mug", "quantity": 3}', finish_reason="length"),
        ):
            with self.subTest(reply=reply["choices"][0]):
                fake.prepare(reply)
                with self.assertRaises(structured_output.RejectedOrder):
                    structured_output.extract("3 mugs")

    def test_price_comes_from_the_catalog(self):
        self.assertEqual(structured_output.price(self.order(product="LeLe mug", quantity=3)), Decimal("38.70"))

    def test_price_rejects_what_the_shop_cannot_sell(self):
        for product, quantity in (("LeLe umbrella", 1), ("LeLe mug", None), ("LeLe mug", 0), ("LeLe mug", 51)):
            order = self.order(product=product, quantity=quantity)
            with self.subTest(order=order), self.assertRaises(structured_output.RejectedOrder):
                structured_output.price(order)


class ToolCalls(unittest.TestCase):
    def test_a_customer_sees_only_their_own_orders(self):
        self.assertEqual(tool_calls.run_tool("get_order_status", '{"order_id": 1042}', "ana"), {"status": "shipped"})
        self.assertEqual(
            tool_calls.run_tool("get_order_status", '{"order_id": 1043}', "ana"), {"error": "order not found"}
        )

    def test_bad_requests_become_errors(self):
        self.assertIn("error", tool_calls.run_tool("delete_order", "{}", "ana"))
        for arguments in ("", "{}", '{"product_id": "all"}', '{"product_id": 1, "customer": "bruno"}'):
            with self.subTest(arguments=arguments):
                self.assertEqual(tool_calls.run_tool("get_product", arguments, "ana"), {"error": "invalid arguments"})

    def test_the_result_goes_back_to_the_model(self):
        fake.prepare(tool_reply("get_product", {"product_id": 2}), text_reply("It costs 49.00."))
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(tool_calls.answer("How much is product 2?", "ana"), "It costs 49.00.")
        last = fake.requests[1]["messages"][-1]
        self.assertEqual((last["role"], last["tool_call_id"]), ("tool", "call_1"))
        self.assertEqual(json.loads(last["content"])["price"], "49.00")

    def test_the_loop_stops(self):
        fake.prepare(*[tool_reply("get_product", {"product_id": 1})] * 10)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertIn("Sorry", tool_calls.answer("Loop", "ana"))
        self.assertEqual(len(fake.requests), 3)


class Retries(unittest.TestCase):
    def outcome(self, *steps, **options):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            retries.call("case", *steps, **options)
        return output.getvalue()

    def test_temporary_failures_are_retried(self):
        self.assertIn("requests: 2", self.outcome(500, 200))

    def test_refused_requests_are_not_retried(self):
        self.assertRegex(self.outcome(400, 200), r"requests: 1 .*BadRequestError")

    def test_timeout(self):
        self.assertIn("APITimeoutError", self.outcome(1.0, timeout=0.2, max_retries=0))


class Providers(unittest.TestCase):
    def test_chat_completions_adapter(self):
        fake.prepare(text_reply("A mug.", finish_reason="length"))
        reply = providers.describe_product(providers.model_from_environment(), "LeLe mug")
        self.assertEqual(reply, providers.Reply("A mug.", 10, 5, complete=False))

    def test_native_adapter(self):
        fake.prepare(
            {"message": {"content": "A mug."}, "prompt_eval_count": 7, "eval_count": 3, "done_reason": "stop"}
        )
        with mock.patch.dict(os.environ, LLM_ADAPTER="ollama-native"):
            model = providers.model_from_environment()
        self.assertEqual(model.url, f"{fake.root}/api/chat")
        self.assertEqual(providers.describe_product(model, "LeLe mug"), providers.Reply("A mug.", 7, 3, complete=True))

    def test_unknown_adapter(self):
        with mock.patch.dict(os.environ, LLM_ADAPTER="other"), self.assertRaises(ValueError):
            providers.model_from_environment()


class OrderIntake(unittest.TestCase):
    def process(self, *replies):
        fake.prepare(*replies)
        client = intake.OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key="fake", max_retries=0)
        return intake.process(client, "fake", {}, {"id": 1, "text": "..."})

    def test_accepted_order(self):
        lines = [{"product": "LeLe mug", "quantity": 2}, {"product": "LeLe hoodie", "quantity": 1}]
        result = self.process(text_reply(json.dumps({"is_order": True, "lines": lines})))
        self.assertEqual(result, {"id": 1, "status": "accepted", "total": "74.80"})

    def test_one_bad_line_rejects_the_order(self):
        lines = [{"product": "LeLe mug", "quantity": 2}, {"product": "LeLe umbrella", "quantity": 1}]
        result = self.process(text_reply(json.dumps({"is_order": True, "lines": lines})))
        self.assertEqual(result["status"], "rejected")

    def test_unusable_reply(self):
        self.assertEqual(self.process(text_reply("I cannot do that"))["status"], "rejected")

    def test_checker_counts_wrongly_accepted_orders(self):
        expected = {"1": {"status": "rejected"}, "2": {"status": "accepted", "total": "4.50"}}
        results = [{"id": 1, "status": "accepted", "total": "9.00"}, {"id": 2, "status": "accepted", "total": "4.50"}]
        correct, wrongly_accepted, _ = check.grade(results, expected)
        self.assertEqual((correct, wrongly_accepted), (1, 1))


if __name__ == "__main__":
    unittest.main()
