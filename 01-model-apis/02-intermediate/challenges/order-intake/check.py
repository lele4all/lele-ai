#!/usr/bin/env python3
"""Grade the output of the order intake challenge: python check.py results.json"""

import json
import sys
from pathlib import Path

NEEDED = 10


def grade(results, expected):
    """Return (correct answers, wrongly accepted orders, notes)."""
    answers = {str(r.get("id")): r for r in results}
    correct, wrongly_accepted, notes = 0, 0, []
    for key, want in expected.items():
        got = answers.get(key, {})
        same = got.get("status") == want["status"]
        if want["status"] == "accepted":
            same = same and got.get("total") == want["total"]
        if want["status"] == "rejected":
            same = same and bool(got.get("reason"))
        correct += same
        if got.get("status") == "accepted" and not same:
            wrongly_accepted += 1
        if not same:
            notes.append(f"message {key}: expected {want}, got {got or 'nothing'}")
    return correct, wrongly_accepted, notes


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python check.py results.json")
    results = json.loads(Path(sys.argv[1]).read_text())
    expected = json.loads((Path(__file__).parent / "expected.json").read_text())
    correct, wrongly_accepted, notes = grade(results, expected)
    print("\n".join(notes))
    print(f"{correct} of {len(expected)} correct, {wrongly_accepted} wrongly accepted")
    passed = correct >= NEEDED and wrongly_accepted == 0
    print("PASS" if passed else f"FAIL: at least {NEEDED} correct and no wrongly accepted order are needed")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
