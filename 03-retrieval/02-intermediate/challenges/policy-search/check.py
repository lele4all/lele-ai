"""Grade a policy search with questions that are not in the lessons.

    python check.py start.py
"""

import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "examples"))

LIMIT = 3
# How many of the 6 questions of each kind must have the expected chunk among the first three.
MINIMUM = {"same_words": 6, "other_words": 5, "code": 6}


def load(path):
    spec = importlib.util.spec_from_file_location("candidate", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.search


def evaluate(search, questions):
    """Return the number of questions found for each kind, and one line for each that was missed."""
    found, missed = defaultdict(int), []
    for question in questions:
        ids = list(search(question["question"]))[:LIMIT]
        if question["expected"] in ids:
            found[question["kind"]] += 1
        else:
            missed.append(f"{question['id']}: expected {question['expected']}, got {', '.join(ids) or 'nothing'}")
    return dict(found), missed


def passes(found):
    return all(found.get(kind, 0) >= minimum for kind, minimum in MINIMUM.items())


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python check.py your_search.py")
    from store import connect

    search = load(sys.argv[1])
    questions = [json.loads(line) for line in (HERE / "held-out.jsonl").read_text().splitlines()]
    with connect() as connection:
        found, missed = evaluate(lambda question: search(connection, question, LIMIT), questions)
    print("\n".join(missed))
    print(", ".join(f"{kind} {found.get(kind, 0)} of 6 (needs {minimum})" for kind, minimum in MINIMUM.items()))
    if not passes(found):
        sys.exit("FAIL")
    print("PASS")


if __name__ == "__main__":
    main()
