"""Record real answers once, and replay them in tests.

    python replay.py     # asks the model again and writes recordings.json
"""

import hashlib
import json
from pathlib import Path

RECORDINGS = Path(__file__).parent / "recordings.json"
QUESTIONS = (
    "How much does express shipping cost?",
    "Can I return an opened sticker pack?",
    "Who founded the LeLe Shop?",
)


def key(messages):
    """The same messages always give the same key. Any change in the prompt or the policy gives another one."""
    return hashlib.sha256(json.dumps(messages, sort_keys=True).encode()).hexdigest()[:16]


class Replay:
    """Use an object of this class as `send`: it returns the recorded answer, or fails when there is none."""

    def __init__(self, path=RECORDINGS):
        self.recordings = json.loads(Path(path).read_text())

    def __call__(self, messages):
        try:
            return self.recordings[key(messages)]["answer"]
        except KeyError:
            raise LookupError(
                "No recording for these messages. The prompt or the policy changed: run replay.py and review the new answers."
            ) from None


def main():
    from assistant import build_messages, send_to_model

    recordings = {}
    for question in QUESTIONS:
        messages = build_messages(question, "v2")
        recordings[key(messages)] = {"question": question, "answer": send_to_model(messages)}
    RECORDINGS.write_text(json.dumps(recordings, indent=2) + "\n")
    print(RECORDINGS.read_text())


if __name__ == "__main__":
    main()
