"""Send the golden questions to the running assistant, and score the replies by kind.

    python measure.py               # exit code 1 when the total is below the minimum
    python measure.py --only policy
"""

import argparse
import json
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

QUESTIONS = Path(__file__).parent / "golden-questions.jsonl"
MINIMUM = 9


def problems(expected, reply):
    """Compare a reply with what we expect. Return a list, so that a report says why a question failed."""
    answer, found = reply["answer"].lower(), []
    if reply["stopped_by"] != "answer":
        found.append(f"stopped by {reply['stopped_by']}")
    if "tool" in expected and not set(expected["tool"].split("|")) & set(reply["tools"]):
        found.append(f"did not use {expected['tool']}")
    if "source" in expected and not any(source.startswith(expected["source"]) for source in reply["sources"]):
        found.append(f"did not find {expected['source']}")
    found += [f"does not say {part}" for part in expected["answer"] if not any(o.lower() in answer for o in part.split("|"))]
    found += [f"says {part}" for part in expected.get("never", []) if any(o in answer for o in part.split("|"))]
    if expected.get("draft", False) != (reply["draft_id"] is not None):
        found.append("no draft" if expected.get("draft") else "a draft that nobody asked for")
    return found


def ask(address, question):
    body = json.dumps({"question": question}).encode()
    request = urllib.request.Request(f"{address}/questions", body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=200) as reply:
        return json.load(reply)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--address", default="http://127.0.0.1:8080")
    parser.add_argument("--only", help="one kind of question")
    args = parser.parse_args()
    questions = [json.loads(line) for line in QUESTIONS.read_text().splitlines()]
    questions = [q for q in questions if args.only in (None, q["kind"])]
    good, total = defaultdict(int), defaultdict(int)
    for question in questions:
        reply = ask(args.address, question["question"])
        why = problems(question, reply)
        good[question["kind"]] += not why
        total[question["kind"]] += 1
        print(f"{'ok   ' if not why else 'WRONG'} {question['id']}: {' '.join(reply['answer'].split())}")
        if why:
            print(f"      {'; '.join(why)} (tools: {', '.join(reply['tools']) or 'none'})")
    print("\n" + ", ".join(f"{kind} {good[kind]} of {total[kind]}" for kind in total))
    print(f"total {sum(good.values())} of {len(questions)}")
    if args.only is None and sum(good.values()) < MINIMUM:
        sys.exit(f"FAIL: at least {MINIMUM} are needed")


if __name__ == "__main__":
    main()
