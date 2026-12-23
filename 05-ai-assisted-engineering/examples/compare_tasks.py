"""Give the same model a vague task and a task with rules, and count the acceptance criteria that pass.

    python compare_tasks.py            # 3 attempts for each task, about 2 minutes
    python compare_tasks.py --only rules --runs 1 --show
"""

import argparse
import re
from pathlib import Path

from acceptance import CASES
from sandbox import problems

TASKS = Path(__file__).parent / "tasks"
FORMAT = "\n\nReply with one Python code block and nothing else."
NAMES = [name for name, _, _ in CASES]
VERSIONS = ("vague", "rules", "rules-and-examples")


def send_to_model(messages, seed):
    from connection import MODEL, OPTIONS, client

    reply = client.chat.completions.create(
        model=MODEL, messages=messages, temperature=0.7, seed=seed, max_completion_tokens=900, **OPTIONS
    )
    return reply.choices[0].message.content


def code_of(text):
    """The first code block of a reply, or everything when there is none."""
    block = re.search(r"```(?:python)?\n(.*?)```", text, re.DOTALL)
    return block.group(1) if block else text


def attempt(task, seed, send=send_to_model, check=problems):
    """Ask once, run the code in the sandbox, and return it with the criteria that failed."""
    code = code_of(send([{"role": "user", "content": task + FORMAT}], seed))
    return code, {name: why for name, why in check(code, NAMES).items() if why}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--only", choices=VERSIONS)
    parser.add_argument("--show", action="store_true", help="print the code of each attempt")
    args = parser.parse_args()
    for version in [args.only] if args.only else VERSIONS[:2]:
        task = (TASKS / f"{version}.txt").read_text().strip()
        results = [attempt(task, seed) for seed in range(args.runs)]
        print(f"\n{version}: {sum(not found for _, found in results)} of {args.runs} attempts pass every check", flush=True)
        for number, (code, found) in enumerate(results, 1):
            print(f"  attempt {number}: {len(NAMES) - len(found)} of {len(NAMES)} checks")
            for check, why in list(found.items())[:2]:
                print(f"    {check}: {why[:110]}")
            if args.show:
                print(code)


if __name__ == "__main__":
    main()
