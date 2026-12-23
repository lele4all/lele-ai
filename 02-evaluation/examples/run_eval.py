"""Ask every question of the dataset several times, grade the answers, and print a score.

    python run_eval.py --prompt v1 --runs 3 --output results/v1.json
    python run_eval.py --regrade results/v1.json     # after you change a check: no new calls to the model
"""

import argparse
import json
import os
from collections import defaultdict
from pathlib import Path

from checks import grade

HERE = Path(__file__).parent


def load_cases(path=HERE / "dataset.jsonl"):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def evaluate(answer, cases, runs):
    """Call `answer(question)` for every case. Any function works, so tests can pass one that uses no model."""
    results = []
    for run in range(1, runs + 1):
        for case in cases:
            text = answer(case["question"])
            problems = grade(case, text)
            results.append(
                {"id": case["id"], "kind": case["kind"], "run": run, "correct": not problems, "problems": problems,
                 "answer": text}
            )
    return results


def regrade(results, cases):
    """Apply the current checks to answers that were saved earlier."""
    by_id = {case["id"]: case for case in cases}
    graded = [{**r, "problems": grade(by_id[r["id"]], r["answer"])} for r in results]
    return [{**r, "correct": not r["problems"]} for r in graded]


def share(results):
    return sum(r["correct"] for r in results) / len(results)


def report(results):
    """Return the score as text: total, by kind, by run, and the cases that failed."""
    by_kind, by_run, by_case = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in results:
        by_kind[r["kind"]].append(r)
        by_run[r["run"]].append(r)
        by_case[r["id"]].append(r)
    lines = [f"score: {share(results):.0%} ({sum(r['correct'] for r in results)} of {len(results)})"]
    lines += [f"  {kind}: {share(rows):.0%}" for kind, rows in by_kind.items()]
    lines.append("by run: " + ", ".join(f"{share(rows):.0%}" for rows in by_run.values()))
    for case_id, rows in by_case.items():
        failed = [r for r in rows if not r["correct"]]
        if failed:
            lines.append(f"{case_id} failed {len(failed)} of {len(rows)}: {'; '.join(failed[0]['problems'])}")
            lines.append(f"    {' '.join(failed[0]['answer'].split())[:160]}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prompt", default="v1", help="name of a file in prompts/ (default: v1)")
    parser.add_argument("--runs", type=int, default=3, help="times each question is asked (default: 3)")
    parser.add_argument("--output", type=Path, help="save every answer in this JSON file")
    parser.add_argument("--regrade", type=Path, help="grade the answers of this file again, without the model")
    args = parser.parse_args()

    if args.regrade:
        summary = json.loads(args.regrade.read_text())
        summary["results"] = regrade(summary["results"], load_cases())
        args.output = args.output or args.regrade
    else:
        from assistant import answer  # Imported here, so that regrading and tests need no model.

        results = evaluate(lambda question: answer(question, args.prompt), load_cases(), args.runs)
        summary = {"prompt": args.prompt, "model": os.environ["LLM_MODEL"], "results": results}

    print(f"prompt {summary['prompt']}, model {summary['model']}")
    print(report(summary["results"]))
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(summary, indent=2) + "\n")


if __name__ == "__main__":
    main()
