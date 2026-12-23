"""Give the agent a tool that never helps, and see which limit stops it.

    python limits.py
"""

from agent import Arguments, Limits, Tool, run

QUESTION = "Where is the parcel of my order 1042? Check it again until you know."


class NoArguments(Arguments):
    pass


def busy(arguments):
    return {"status": "The carrier is busy. Try again."}


def main():
    tool = Tool("track_parcel", "Get the position of the parcel of this customer.", NoArguments, busy)
    for limits in (Limits(steps=4), Limits(steps=100, tokens=2_000), Limits(steps=100, seconds=5)):
        outcome = run(QUESTION, [tool], limits)
        print(f"{limits}\n  stopped by {outcome.stopped_by}: {outcome.steps} steps, {outcome.tokens} tokens")
        print(f"  {outcome.answer}")


if __name__ == "__main__":
    main()
