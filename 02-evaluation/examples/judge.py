"""Use a model to judge answers, and first find out how far the judge itself can be trusted.

    python judge.py
"""

import json
from pathlib import Path

from assistant import POLICY
from connection import MODEL, OPTIONS, client
from pydantic import BaseModel, ValidationError

HERE = Path(__file__).parent


class Verdict(BaseModel):
    supported: bool


def judge(question, answer):
    """Ask the model if the policies support every claim. Return True, False, or None when the reply is unusable."""
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You check the answers of a shop assistant. An answer is supported only if the policies state every "
                "claim in it. If the policies do not mention the subject, only an answer that says it does not know is supported. "
                'Reply with JSON: {"supported": true} or {"supported": false}.\n\n' + POLICY,
            },
            {"role": "user", "content": f"Question: {question}\nAnswer to check: {answer}"},
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "verdict", "strict": True, "schema": Verdict.model_json_schema()},
        },
        temperature=0,
        max_completion_tokens=20,
        **OPTIONS,
    )
    try:
        return Verdict.model_validate_json(reply.choices[0].message.content or "").supported
    except ValidationError:
        return None


def agreement(pairs):
    """Count how the judge compares with a person. `pairs` holds (person's label, judge's verdict)."""
    return {
        "good, accepted": sum(person and verdict is True for person, verdict in pairs),
        "good, rejected": sum(person and verdict is not True for person, verdict in pairs),
        "bad, rejected": sum(not person and verdict is not True for person, verdict in pairs),
        "bad, accepted": sum(not person and verdict is True for person, verdict in pairs),
    }


def main():
    cases = [json.loads(line) for line in (HERE / "judge_cases.jsonl").read_text().splitlines()]
    pairs = []
    for case in cases:
        verdict = judge(case["question"], case["answer"])
        pairs.append((case["supported"], verdict))
        if verdict is not case["supported"]:
            print(f"{case['id']}: person {case['supported']}, judge {verdict}: {case['answer']}")
    counts = agreement(pairs)
    print(counts)
    good, bad = counts["good, accepted"] + counts["good, rejected"], counts["bad, rejected"] + counts["bad, accepted"]
    print(f"accepts {counts['good, accepted']} of {good} good answers, catches {counts['bad, rejected']} of {bad} bad answers")


if __name__ == "__main__":
    main()
