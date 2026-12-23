"""Reference solution of the ticket prompts challenge: evaluate both prompts on the same tickets and compare them.

    python classify.py --runs 2
"""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

TOPIC = Path(__file__).resolve().parents[3]
CHALLENGE = TOPIC / "02-intermediate" / "challenges" / "ticket-prompts"
sys.path.insert(0, str(TOPIC / "examples"))

from compare import compare  # noqa: E402

CATEGORIES = {"damaged", "delivery", "payment", "product_question"}


def load_tickets():
    return [json.loads(line) for line in (CHALLENGE / "tickets.jsonl").read_text().splitlines()]


def evaluate(send, prompt, tickets, runs):
    """Classify every ticket. An answer that is not exactly one category is wrong, and is recorded as "invalid"."""
    results = []
    for run in range(1, runs + 1):
        for ticket in tickets:
            text = send([{"role": "system", "content": prompt}, {"role": "user", "content": ticket["text"]}])
            word = text.strip().strip(".").lower()
            category = word if word in CATEGORIES else "invalid"
            results.append(
                {"id": ticket["id"], "run": run, "expected": ticket["category"], "category": category,
                 "correct": category == ticket["category"]}
            )
    return results


def mistakes(results):
    return Counter(f"{r['expected']} -> {r['category']}" for r in results if not r["correct"])


def main():
    from assistant import send_to_model

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=2)
    args = parser.parse_args()
    tickets = load_tickets()
    results = {
        name: evaluate(send_to_model, (CHALLENGE / f"prompt-{name}.txt").read_text(), tickets, args.runs)
        for name in ("a", "b")
    }
    for name, rows in results.items():
        print(f"prompt {name}: {sum(r['correct'] for r in rows)} of {len(rows)} correct; {dict(mistakes(rows))}")
    result = compare(results["a"], results["b"])
    print(f"difference: {(result['b'] - result['a']) * 100:+.0f} points")
    print("b is better in:", ", ".join(result["better"]) or "none")
    print("b is worse in:", ", ".join(result["worse"]) or "none")
    print(f"luck alone gives a difference this large in {result['luck']:.1%} of the shuffles")


if __name__ == "__main__":
    main()
