#!/usr/bin/env python3
"""Check whether a model is good enough and fast enough for the lessons (ADR-0003).

Runs the tasks in tasks.json several times against the model set by the sourced profile, then prints a
Markdown report. A model passes when enough runs are correct and the median answer is fast enough.

    source models/ollama.sh
    python3 models/check-models.py --runs 5
"""

import argparse
import json
import os
import statistics
import sys
import time
from decimal import Decimal, InvalidOperation
from pathlib import Path

from openai import APIStatusError, APITimeoutError, OpenAI

HERE = Path(__file__).parent

POLICY = """\
LeLe Shop policies.
Returns: items can be returned within 30 days of delivery. Opened sticker packs cannot be returned.
Refunds: money is refunded within 7 business days after the item reaches the warehouse.
Damaged items: the shop pays for return shipping. In every other case, the customer pays.
Shipping: the shop ships to Brazil and Portugal only. Standard shipping takes 5 business days and is free for
orders of 50.00 or more. Express shipping takes 2 business days and always costs 9.90."""

SCHEMAS = {
    "order": {
        "type": "object",
        "properties": {
            "product": {"type": "string", "description": "Product name exactly as written by the customer"},
            "quantity": {"type": "integer"},
            "unit_price": {
                "type": "string",
                "pattern": "^[0-9]+\\.[0-9]{2}$",
                "description": "Digits only, without a currency symbol, for example 12.90",
            },
        },
        "required": ["product", "quantity", "unit_price"],
        "additionalProperties": False,
    },
    "ticket": {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "enum": ["damaged", "delivery", "payment", "product_question"],
                "description": "damaged: the item arrived broken or with a defect. delivery: the package is late or lost. "
                "payment: a problem with a charge. product_question: a question about an item before buying it.",
            },
        },
        "required": ["category"],
        "additionalProperties": False,
    },
}


def tool(name, description, **properties):
    """Describe a function the model may ask the application to call."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties),
                "additionalProperties": False,
            },
        },
    }


TOOLS = [
    tool("list_products", "List every product in the catalog."),
    tool("get_product", "Get one product, with its price.", product_id={"type": "integer"}),
    tool("get_order_status", "Get the shipping status of one order.", order_id={"type": "integer"}),
]


def request_for(task):
    """Build the messages and options for one task."""
    if task["kind"] == "structured":
        system = (
            "Extract the requested fields from the customer's message. Reply with JSON that matches this schema: "
            + json.dumps(SCHEMAS[task["schema"]])
        )
        schema = {"name": task["schema"], "strict": True, "schema": SCHEMAS[task["schema"]]}
        options = {"response_format": {"type": "json_schema", "json_schema": schema}}
    elif task["kind"] == "tool":
        system = "You help customers of the LeLe Shop. Use a tool when you need shop data. Otherwise, just reply."
        options = {"tools": TOOLS}
    else:
        system = (
            "Answer the customer's question using only the text below. If the text does not mention the subject of the "
            "question, reply only with NOT_FOUND. Otherwise, reply in one short sentence; if it is a yes or no question, "
            f"start with Yes or No.\n\n{POLICY}"
        )
        options = {}
    messages = [{"role": "system", "content": system}, {"role": "user", "content": task["input"]}]
    return messages, options


def same_price(left, right):
    try:
        return Decimal(str(left)) == Decimal(str(right))
    except InvalidOperation:
        return False


def grade(task, message):
    """Return True when the model's message is correct. Plain rules only: no model judges another model here."""
    expected = task["expected"]
    text = (message.content or "").strip()
    calls = message.tool_calls or []

    if task["kind"] == "structured":
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            return False
        if not isinstance(data, dict) or set(data) != set(expected):
            return False
        return all(
            same_price(data[key], value) if key == "unit_price" else data[key] == value
            for key, value in expected.items()
        )

    if task["kind"] == "tool":
        if expected["tool"] is None:
            return not calls and bool(text)
        if len(calls) != 1 or calls[0].function.name != expected["tool"]:
            return False
        try:
            return json.loads(calls[0].function.arguments or "{}") == expected["arguments"]
        except json.JSONDecodeError:
            return False

    wanted = expected["contains"]
    if wanted == ["NOT_FOUND"]:
        return text.strip(" .\"'`") == "NOT_FOUND"
    if wanted == ["no"]:
        return text.lower().startswith("no") and "NOT_FOUND" not in text
    return "NOT_FOUND" not in text and all(value.lower() in text.lower() for value in wanted)


def run(client, model, effort, task):
    """Call the model once. Return (correct, seconds, note)."""
    messages, options = request_for(task)
    if effort:
        options["reasoning_effort"] = effort
    start = time.monotonic()
    try:
        # Every correct answer fits in far fewer tokens. The limit stops a model that repeats itself.
        reply = client.chat.completions.create(model=model, messages=messages, max_completion_tokens=300, **options)
    except APITimeoutError:
        return False, time.monotonic() - start, "timeout"
    message = reply.choices[0].message
    shown = message.content or [(c.function.name, c.function.arguments) for c in message.tool_calls or []]
    return grade(task, message), time.monotonic() - start, str(shown)[:200]


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=5, help="times each task is repeated (default: 5)")
    parser.add_argument("--min-correct", type=float, default=0.90, help="share of correct runs needed (default: 0.90)")
    parser.add_argument("--max-median", type=float, default=30, help="median seconds allowed (default: 30)")
    parser.add_argument("--output", type=Path, help="also write every run to this JSON file")
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be at least 1")

    try:
        base_url, api_key, model = (os.environ[name] for name in ("LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"))
    except KeyError as missing:
        sys.exit(f"{missing} is not set. Source a profile first: source models/ollama.sh")
    effort = os.environ.get("LLM_REASONING_EFFORT", "")
    client = OpenAI(base_url=base_url, api_key=api_key, timeout=180, max_retries=0)
    tasks = json.loads((HERE / "tasks.json").read_text())

    try:
        # The first call loads the model into memory, so it is not measured.
        client.chat.completions.create(model=model, messages=[{"role": "user", "content": "Hi"}], max_completion_tokens=5)
        results = []
        for number in range(1, args.runs + 1):
            for task in tasks:
                correct, seconds, note = run(client, model, effort, task)
                results.append(
                    {"task": task["id"], "kind": task["kind"], "run": number, "correct": correct,
                     "seconds": round(seconds, 2), "reply": note}
                )
                print("." if correct else "F", end="", file=sys.stderr, flush=True)
            print(file=sys.stderr)
    except APIStatusError as error:
        sys.exit(f"The server refused the request: {error}")

    share = sum(r["correct"] for r in results) / len(results)
    median = statistics.median(r["seconds"] for r in results)
    passed = share >= args.min_correct and median <= args.max_median

    print(f"### {model}: {'PASS' if passed else 'FAIL'}\n")
    print("| Tasks | Correct runs | Median seconds | Slowest seconds |\n| --- | --- | --- | --- |")
    for kind in ("structured", "tool", "grounded", "all"):
        rows = [r for r in results if kind in (r["kind"], "all")]
        times = [r["seconds"] for r in rows]
        print(f"| {kind} | {sum(r['correct'] for r in rows)} of {len(rows)} "
              f"| {statistics.median(times):.1f} | {max(times):.1f} |")
    failures = {}
    for r in results:
        if not r["correct"]:
            failures.setdefault(r["task"], []).append(r["reply"])
    if failures:
        print("\n| Failed task | Failed runs | Example reply |\n| --- | --- | --- |")
        for name, replies in failures.items():
            example = replies[0].replace("|", "\\|").replace("\n", " ")
            print(f"| {name} | {len(replies)} of {args.runs} | {example} |")
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps({"model": model, "results": results}, indent=2) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
