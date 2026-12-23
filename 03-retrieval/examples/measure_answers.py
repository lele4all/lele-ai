"""Measure the complete path: search, then answer. Compare both ways to answer with the same chunks.

    python measure_answers.py --runs 1
"""

import argparse
from collections import Counter

import ask
import evidence
from measure import load_questions, position

LIMIT = 3
METHODS = {"ask": ask.answer, "evidence": evidence.answer}


def grade(question, hits, text):
    """Say what happened, and whose fault it is."""
    refused = text == ask.DONT_KNOW
    if question["kind"] == "unknown":
        return "refused well" if refused else "NOT REFUSED"
    if position(hits, question["evidence"]) is None:
        return "not found, refused" if refused else "NOT FOUND, ANSWERED"
    if refused:
        return "refused too much"
    lowered = text.lower()
    # A "|" separates words that are equally right: "resist|survive".
    right = all(any(option in lowered for option in part.lower().split("|")) for part in question["answer"])
    return "correct" if right else "WRONG"


def main():
    from embeddings import embed_question
    from search import hybrid_search
    from store import connect

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=1)
    args = parser.parse_args()
    questions = load_questions()
    # All the searches come first, so that the two models change places in memory only once.
    vectors = [embed_question(q["question"]) for q in questions]
    with connect() as connection:
        found = [hybrid_search(connection, q["question"], v, LIMIT) for q, v in zip(questions, vectors, strict=True)]
    for name, answer in METHODS.items():
        results = Counter()
        print(f"\n{name}")
        for _ in range(args.runs):
            for question, hits in zip(questions, found, strict=True):
                text, _ = answer(question["question"], hits)
                result = grade(question, hits, text)
                results[result] += 1
                if result not in ("correct", "refused well"):
                    print(f"  {question['id']:9} {result}: {text[:110]}")
        print(f"  {dict(results)}")


if __name__ == "__main__":
    main()
