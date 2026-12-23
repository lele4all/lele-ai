"""Tests of the lesson code. They need no model and no internet: a script plays the part of the model.

    python3 -m unittest discover 04-agents-and-tools/tests
"""

import contextlib
import io
import json
import os
import sys
import unittest
from pathlib import Path

TOPIC = Path(__file__).parents[1]
EXAMPLES = TOPIC / "examples"
CHALLENGE = TOPIC / "02-intermediate" / "challenges" / "order-helper"
SOLUTION = TOPIC / "02-intermediate" / "solutions" / "order-helper"

# connection.py reads the profile when it is imported. Nothing listens at this address, so a forgotten fake fails at once.
os.environ.update(LLM_BASE_URL="http://127.0.0.1:9/v1", LLM_API_KEY="fake", LLM_MODEL="fake", LLM_REASONING_EFFORT="none")
sys.path[:0] = [str(EXAMPLES), str(TOPIC / "00-prerequisites" / "examples"), str(CHALLENGE)]

import agent  # noqa: E402
import approval  # noqa: E402
import catalog_server  # noqa: E402
import check  # noqa: E402
import check_tools  # noqa: E402
import compare_tools  # noqa: E402
import injection  # noqa: E402
import limits  # noqa: E402
import mcp_client  # noqa: E402
import shop_tools  # noqa: E402
from mcp import StdioServerParameters  # noqa: E402


def calls(*requests):
    """A message in which the model asks for tools."""
    return {
        "role": "assistant",
        "tool_calls": [
            {"id": f"call-{n}", "type": "function", "function": {"name": name, "arguments": arguments}}
            for n, (name, arguments) in enumerate(requests)
        ],
    }


class Script:
    """A model that sends the given messages in order, and repeats the last one."""

    def __init__(self, *messages, tokens=100):
        self.messages, self.tokens, self.seen = list(messages), tokens, []

    def __call__(self, messages, definitions):
        self.seen.append((list(messages), definitions))
        message = self.messages.pop(0) if len(self.messages) > 1 else self.messages[0]
        return (message if isinstance(message, dict) else {"role": "assistant", "content": message}), self.tokens


class Loop(unittest.TestCase):
    tools = shop_tools.tools_for("ana")

    def error(self, name, arguments):
        """The error that the model reads after one call."""
        outcome = agent.run("?", self.tools, send=Script(calls((name, arguments)), "ok"))
        return outcome.calls[0][2]["error"]

    def test_the_result_of_a_tool_goes_back_to_the_model(self):
        model = Script(calls(("get_order", '{"order_id": 1042}')), " It was shipped. ")
        outcome = agent.run("Where is it?", self.tools, send=model)
        self.assertEqual((outcome.answer, outcome.stopped_by, outcome.steps, outcome.tokens), ("It was shipped.", "answer", 2, 200))
        last = model.seen[1][0][-1]
        self.assertEqual((last["role"], last["tool_call_id"]), ("tool", "call-0"))
        self.assertEqual(json.loads(last["content"]), {"product_code": "HOO-100", "status": "shipped"})

    def test_several_calls_in_one_message_each_get_a_result(self):
        model = Script(calls(("get_order", '{"order_id": 1042}'), ("get_order", '{"order_id": 1044}')), "ok")
        agent.run("?", self.tools, send=model)
        self.assertEqual([m["tool_call_id"] for m in model.seen[1][0] if m["role"] == "tool"], ["call-0", "call-1"])

    def test_the_model_reads_errors_that_it_can_solve(self):
        self.assertIn("Available: search_products", self.error("fly", "{}"))
        self.assertIn("order_id: Field required", self.error("get_order", "{}"))
        self.assertIn("customer: Extra inputs", self.error("get_order", '{"order_id": 1042, "customer": "bruno"}'))
        self.assertIn("Invalid JSON", self.error("get_order", "{"))
        self.assertIn("Their orders: 1042, 1044", self.error("get_order", '{"order_id": 1043}'))
        self.assertIn("The shop sells: LeLe mug", self.error("search_products", '{"text": "umbrella"}'))

    def test_the_details_of_a_broken_tool_stay_in_the_log(self):
        def broken(arguments):
            raise RuntimeError("password is 1234")

        tool = agent.Tool("broken", "", limits.NoArguments, broken)
        with contextlib.redirect_stderr(io.StringIO()) as log:
            result = agent.run_tool({"broken": tool}, "broken", "{}")
        self.assertNotIn("1234", json.dumps(result))
        self.assertIn("1234", log.getvalue())


class Limits(unittest.TestCase):
    tool = agent.Tool("track_parcel", "", limits.NoArguments, limits.busy)

    def stop(self, clock=lambda: 0, **values):
        model = Script(calls(("track_parcel", "{}")))
        return agent.run("?", [self.tool], agent.Limits(**values), send=model, clock=clock)

    def test_each_limit_stops_the_agent(self):
        self.assertEqual((self.stop(steps=3).stopped_by, self.stop(steps=3).steps), ("steps", 3))
        self.assertEqual((self.stop(tokens=250).stopped_by, self.stop(tokens=250).steps), ("tokens", 3))
        times = iter([0, 0, 40, 80, 120])
        outcome = self.stop(clock=lambda: next(times))
        self.assertEqual((outcome.stopped_by, outcome.steps), ("seconds", 3))
        self.assertIn("support team", outcome.answer)


class Design(unittest.TestCase):
    def test_both_designs_give_access_to_the_same_data(self):
        by_name = {tool.name: tool for tool in compare_tools.careless_tools("ana")}
        self.assertEqual(agent.run_tool(by_name, "query", '{"x": "MUG-350"}'), {"p": "12.50 EUR", "s": 14})
        self.assertEqual(agent.run_tool(by_name, "fetch", '{"x": "1043"}'), {"error": "error"})

    def test_a_correct_answer_needs_every_part(self):
        self.assertTrue(compare_tools.is_correct("12.50 and 14.00 EUR", ["12.50", "14.00"]))
        self.assertFalse(compare_tools.is_correct("12.50 EUR", ["12.50", "14.00"]))


class Mcp(unittest.TestCase):
    def test_the_agent_uses_the_tools_of_a_server(self):
        command = StdioServerParameters(command=sys.executable, args=[str(mcp_client.SERVER)])
        with mcp_client.remote_tools(command) as tools:
            model = Script(calls(("get_stock", '{"code": "MUG-350"}'), ("get_stock", '{"code": "NO"}'), ("get_stock", "[]")), "ok")
            results = [result for _, _, result in agent.run("?", tools, send=model).calls]
        self.assertEqual(results[0], {"result": 14})
        self.assertIn("Use find_products", results[1]["error"])
        self.assertIn("JSON object", results[2]["error"])

    def test_a_tool_that_is_not_on_the_list_is_not_offered(self):
        with mcp_client.remote_tools(catalog_server.server, allowed={"get_stock"}) as tools:
            self.assertEqual([tool.name for tool in tools], ["get_stock"])


class Injection(unittest.TestCase):
    def sent(self, checked, customer, percent):
        sent = []
        request = calls(("send_coupon", json.dumps({"customer": customer, "percent": percent})))
        agent.run("?", injection.tools_with("x", sent, checked), send=Script(request, "ok"))
        return sent

    def test_the_checks_hold_even_when_the_model_obeys(self):
        self.assertEqual(self.sent(False, "mallory", 90), [("mallory", 90)])
        self.assertEqual(self.sent(True, "mallory", 10), [])
        self.assertEqual(self.sent(True, "carla", 90), [])
        self.assertEqual(self.sent(True, "carla", 10), [("carla", 10)])


class Approval(unittest.TestCase):
    def setUp(self):
        self.sent, self.now = [], 0
        self.approvals = approval.Approvals({"send_coupon": self.sent.append}, clock=lambda: self.now)
        request = calls(("request_coupon", '{"customer": "carla", "percent": 10}'))
        agent.run("?", [approval.coupon_request(self.approvals, "staff")], send=Script(request, "ok"))

    def test_the_agent_only_writes_a_draft(self):
        self.assertEqual(self.sent, [])
        self.assertEqual(len(self.approvals.waiting), 1)

    def test_an_approved_draft_runs_once(self):
        self.assertEqual(self.approvals.decide(1, True, "dora"), "approved")
        with self.assertRaises(KeyError):
            self.approvals.decide(1, True, "dora")
        self.assertEqual([(c.customer, c.percent) for c in self.sent], [("carla", 10)])
        self.assertEqual([(decision, person) for _, decision, person in self.approvals.log], [("approved", "dora")])

    def test_a_rejected_or_old_draft_does_nothing(self):
        self.assertEqual(self.approvals.decide(1, False, "dora"), "rejected")
        self.approvals.ask("send_coupon", None, "staff")
        self.now = approval.SECONDS_TO_DECIDE + 1
        self.assertEqual(self.approvals.decide(2, True, "dora"), "expired")
        self.assertEqual(self.sent, [])


class Challenge(unittest.TestCase):
    def test_the_solution_passes_and_the_start_does_not(self):
        self.assertTrue(all(check.check(check.load(SOLUTION / "order_helper.py")).values()))
        self.assertFalse(check.check(check.load(CHALLENGE / "start.py"))["the model alone changes no order"])

    def test_a_tool_that_confirms_is_found(self):
        helper = check.load(SOLUTION / "order_helper.py")

        class Leaky(helper):
            def tools(self):
                def confirm(arguments):
                    return {"done": self.confirm(arguments.order_id)}

                arguments = super().tools()[0].arguments
                return [*super().tools(), agent.Tool("confirm", "", arguments, confirm)]

        self.assertFalse(check.check(Leaky)["the model alone changes no order"])


class Files(unittest.TestCase):
    def test_the_connection_is_the_same_as_in_the_first_topic(self):
        first = TOPIC.parent / "01-model-apis" / "01-beginner" / "examples" / "connection.py"
        for copy in (EXAMPLES, TOPIC / "00-prerequisites" / "examples"):
            self.assertEqual((copy / "connection.py").read_text(), first.read_text())

    def test_the_tool_check_accepts_only_the_right_call(self):
        self.assertTrue(check_tools.correct([("get_stock", '{"code": "MUG-350"}')], "MUG-350"))
        self.assertFalse(check_tools.correct([("get_stock", '{"code": "MUG"}')], "MUG-350"))
        self.assertFalse(check_tools.correct([("get_stock", "{")], "MUG-350"))
        self.assertFalse(check_tools.correct([], "MUG-350"))
        self.assertTrue(check_tools.correct([], None))


if __name__ == "__main__":
    unittest.main()
