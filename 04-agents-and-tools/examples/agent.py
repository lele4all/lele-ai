"""An agent in one file: a model, some tools, a loop, and limits.

    python agent.py "Is the metal mug available? If not, what other mug do you have?"
"""

import json
import sys
import time
from collections.abc import Callable
from dataclasses import dataclass, field

from pydantic import BaseModel, ConfigDict, ValidationError

INSTRUCTIONS = """You help customers of the LeLe Shop. Use the tools to find facts, and never invent products, prices, or orders.
You can use several tools, one after another. When you know enough, answer in one or two short sentences."""


class Arguments(BaseModel):
    """The base of all tool arguments: an unknown argument is an error, not something to ignore."""

    model_config = ConfigDict(extra="forbid")


class ToolError(Exception):
    """A problem that the model can solve. Its text goes back to the model."""


@dataclass
class Tool:
    name: str
    description: str
    arguments: type[Arguments]
    function: Callable

    def definition(self):
        function = {"name": self.name, "description": self.description, "parameters": self.arguments.model_json_schema()}
        return {"type": "function", "function": function}

    def call(self, raw_arguments):
        return self.function(self.arguments.model_validate_json(raw_arguments or "{}"))


@dataclass
class Limits:
    steps: int = 6
    seconds: float = 90
    tokens: int = 12_000


@dataclass
class Outcome:
    answer: str
    stopped_by: str
    calls: list = field(default_factory=list)
    steps: int = 0
    tokens: int = 0


def send_to_model(messages, definitions):
    """Return the message of the model as a dictionary, and the tokens it used."""
    from connection import MODEL, OPTIONS, client

    more = {"tools": definitions} if definitions else {}
    reply = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=0, max_completion_tokens=300, **more, **OPTIONS
    )
    return reply.choices[0].message.model_dump(exclude_none=True), reply.usage.total_tokens


def run_tool(tools, name, raw_arguments):
    """Run one requested call and always return something that the model can read."""
    tool = tools.get(name)
    if tool is None:
        return {"error": f"There is no tool {name!r}. Available: {', '.join(tools)}"}
    try:
        return tool.call(raw_arguments)
    except ValidationError as error:
        problems = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()]
        return {"error": "Invalid arguments. " + "; ".join(problems)}
    except ToolError as error:
        return {"error": str(error)}
    except Exception as error:  # noqa: BLE001 - a broken tool must not stop the agent, and its details are not for the model
        print(f"tool {name} failed: {error!r}", file=sys.stderr)
        return {"error": "The tool failed. Do not try it again."}


def run(question, tools, limits=None, send=send_to_model, instructions=INSTRUCTIONS, clock=time.monotonic):
    """Ask the model, run the tools it requests, and repeat until it answers or reaches a limit."""
    limits, tools = limits or Limits(), {tool.name: tool for tool in tools}
    definitions = [tool.definition() for tool in tools.values()]
    messages = [{"role": "system", "content": instructions}, {"role": "user", "content": question}]
    outcome, start = Outcome("Sorry, I could not finish. Please ask our support team.", "steps"), clock()
    while outcome.steps < limits.steps:
        if clock() - start > limits.seconds:
            outcome.stopped_by = "seconds"
            break
        if outcome.tokens >= limits.tokens:
            outcome.stopped_by = "tokens"
            break
        message, tokens = send(messages, definitions)
        outcome.steps += 1
        outcome.tokens += tokens
        requests = message.get("tool_calls") or []
        if not requests:
            outcome.answer, outcome.stopped_by = message.get("content", "").strip(), "answer"
            break
        messages.append(message)
        for request in requests:
            name, raw = request["function"]["name"], request["function"]["arguments"]
            result = run_tool(tools, name, raw)
            outcome.calls.append((name, raw, result))
            messages.append({"role": "tool", "tool_call_id": request["id"], "content": json.dumps(result)})
    return outcome


def show(outcome):
    for name, raw, result in outcome.calls:
        print(f"  {name}({raw}) -> {json.dumps(result)[:150]}")
    print("answer:", outcome.answer)
    print(f"stopped by: {outcome.stopped_by}, {outcome.steps} steps, {outcome.tokens} tokens")


def main():
    from shop_tools import tools_for

    question = sys.argv[1] if len(sys.argv) > 1 else "Is the metal mug available? If not, what other mug do you have?"
    show(run(question, tools_for("ana")))


if __name__ == "__main__":
    main()
