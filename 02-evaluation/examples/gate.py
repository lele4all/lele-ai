"""Stop a change that lowers the score: exit with an error when an evaluation is below the thresholds.

    python gate.py results/v2.json
"""

import json
import sys
from pathlib import Path

from run_eval import share

THRESHOLDS = Path(__file__).parent / "thresholds.json"


def violations(results, thresholds):
    """Return every reason to stop. An empty list means the evaluation passes."""
    reasons = []
    for kind, minimum in thresholds["minimum"].items():
        rows = [r for r in results if kind in (r["kind"], "all")]
        if not rows:
            reasons.append(f"no results for {kind}")
        elif share(rows) < minimum:
            reasons.append(f"{kind}: {share(rows):.0%} is below {minimum:.0%}")
    for case_id in thresholds["must_pass"]:
        rows = [r for r in results if r["id"] == case_id]
        if not rows or not all(r["correct"] for r in rows):
            reasons.append(f"{case_id} must always pass")
    return reasons


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python gate.py results.json")
    reasons = violations(json.loads(Path(sys.argv[1]).read_text())["results"], json.loads(THRESHOLDS.read_text()))
    if reasons:
        sys.exit("FAIL\n" + "\n".join(reasons))
    print("PASS")


if __name__ == "__main__":
    main()
