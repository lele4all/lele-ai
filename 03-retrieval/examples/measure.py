"""Measure the search alone, without the chat model: is the evidence among the chunks it returns?

    python measure.py
"""

import json
from collections import defaultdict
from pathlib import Path

from search import METHODS
from store import connect

QUESTIONS = Path(__file__).parent / "questions.jsonl"
LIMIT = 3


def load_questions(path=QUESTIONS):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def position(hits, evidence):
    """The place of the first chunk with the evidence, from 1. None when no chunk has it."""
    flat = " ".join(evidence.split())
    return next((n for n, hit in enumerate(hits, 1) if flat in " ".join(hit.content.split())), None)


def summary(positions):
    """Recall: the share of questions with the evidence in the list. MRR: 1 when it is always first, less when it is lower."""
    found = [p for p in positions if p]
    return len(found) / len(positions), sum(1 / p for p in found) / len(positions)


def main():
    from embeddings import embed_question

    questions = [q for q in load_questions() if q["kind"] != "unknown"]
    vectors = [embed_question(q["question"]) for q in questions]
    with connect() as connection:
        for name, search in METHODS.items():
            by_kind, missed = defaultdict(list), []
            for question, vector in zip(questions, vectors, strict=True):
                place = position(search(connection, question["question"], vector, LIMIT), question["evidence"])
                by_kind[question["kind"]].append(place)
                if place is None:
                    missed.append(question["id"])
            recall, mrr = summary([p for places in by_kind.values() for p in places])
            kinds = ", ".join(f"{kind} {summary(places)[0]:.0%}" for kind, places in by_kind.items())
            print(f"{name:8} recall@{LIMIT} {recall:.0%}  MRR {mrr:.2f}  ({kinds})")
            print(f"         missed: {', '.join(missed) or 'none'}")


if __name__ == "__main__":
    main()
