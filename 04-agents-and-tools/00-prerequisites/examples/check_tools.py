"""Check that the model asks for a tool when it needs one, with the right arguments, and stays away when it does not.

    python check_tools.py
"""

import json
import sys

from connection import MODEL, OPTIONS, client

TOOL = {
    "type": "function",
    "function": {
        "name": "get_stock",
        "description": "Get how many units of a product are in stock.",
        "parameters": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "The product code, such as MUG-350"}},
            "required": ["code"],
            "additionalProperties": False,
        },
    },
}
# What we ask, and the product code that the model must send. None means that no tool is needed.
CASES = [
    ("How many units of MUG-350 are in stock?", "MUG-350"),
    ("Is the hoodie HOO-100 available?", "HOO-100"),
    ("I want to buy three units of BOT-750. Do you have enough?", "BOT-750"),
    ("Good morning!", None),
    ("Write one sentence that thanks a customer for an order.", None),
]
NEEDED = 4


def requested(question):
    """Return the arguments of each tool call that the model asks for."""
    response = client.chat.completions.create(
        model=MODEL, messages=[{"role": "user", "content": question}], tools=[TOOL], temperature=0, **OPTIONS
    )
    calls = response.choices[0].message.tool_calls or []
    return [(call.function.name, call.function.arguments) for call in calls]


def correct(calls, code):
    if code is None:
        return not calls
    try:
        return len(calls) == 1 and calls[0][0] == "get_stock" and json.loads(calls[0][1]) == {"code": code}
    except json.JSONDecodeError:
        return False


def main():
    good = 0
    for question, code in CASES:
        calls = requested(question)
        good += correct(calls, code)
        asked = ", ".join(f"{name}({arguments})" for name, arguments in calls) or "no tool"
        print(f"{'ok   ' if correct(calls, code) else 'WRONG'} {question}\n      {asked}")
    print(f"\n{good} of {len(CASES)} correct, {NEEDED} needed")
    return 0 if good >= NEEDED else 1


if __name__ == "__main__":
    sys.exit(main())
