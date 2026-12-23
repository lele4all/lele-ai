"""Measure two designs of the same tools: careless names and errors, against clear ones.

    python compare_tools.py       # all the tasks, about 7 minutes
    python compare_tools.py 3     # only the first 3
"""

import sys

from agent import Arguments, Tool, run
from shop import ORDERS, PRODUCTS, REVIEWS
from shop_tools import tools_for

# Each task has the texts that a correct answer contains. A "|" separates words that are equally right.
TASKS = [
    ("How much is the hoodie?", ["39.90"]),
    ("How many sticker packs are in stock?", ["120"]),
    ("Is the metal mug available?", ["no|not|out of stock|unavailable"]),
    ("Do you have mugs? Tell me the prices.", ["12.50", "14.00"]),
    ("Where is my order 1042?", ["shipped"]),
    ("What did I buy in order 1044?", ["bottle"]),
    ("How much did the product of my order 1042 cost?", ["39.90"]),
    ("What do people say about the hoodie?", ["small|warm"]),
    ("Do customers think that the LeLe mug breaks easily?", ["fall|surviv|no"]),
    ("What is the status of my order 1050?", ["1042|not|no "]),
    ("Which is cheaper, the bottle or the hoodie?", ["bottle"]),
    ("Do you sell umbrellas?", ["no|not"]),
]


class Careless(Arguments):
    x: str


def careless_tools(customer):
    """They work, but the names say little and an error says nothing."""

    def query(arguments):
        product = PRODUCTS.get(arguments.x)
        return {"p": product["price"], "s": product["stock"]} if product else {"error": "error"}

    def fetch(arguments):
        order = ORDERS.get(int(arguments.x)) if arguments.x.isdigit() else None
        return order if order and order["customer"] == customer else {"error": "error"}

    def texts(arguments):
        return REVIEWS.get(arguments.x, {"error": "error"})

    return [
        Tool("query", "Queries the data.", Careless, query),
        Tool("fetch", "Fetches data.", Careless, fetch),
        Tool("texts", "Gets the texts.", Careless, texts),
    ]


def is_correct(answer, expected):
    lowered = answer.lower()
    return all(any(option in lowered for option in part.lower().split("|")) for part in expected)


def main():
    tasks = TASKS[: int(sys.argv[1])] if len(sys.argv) > 1 else TASKS
    for name, tools in {"careless": careless_tools("ana"), "clear": tools_for("ana")}.items():
        correct = calls = errors = 0
        print(f"\n{name}")
        for question, expected in tasks:
            outcome = run(question, tools)
            good = outcome.stopped_by == "answer" and is_correct(outcome.answer, expected)
            correct += good
            calls += len(outcome.calls)
            errors += sum(isinstance(result, dict) and "error" in result for _, _, result in outcome.calls)
            if not good:
                print(f"  WRONG: {question} -> {' '.join(outcome.answer.split())[:110]} ({outcome.stopped_by})")
        print(f"  correct: {correct} of {len(tasks)}, tool calls: {calls}, errors: {errors}")


if __name__ == "__main__":
    main()
