"""Compare two evaluations of the same cases, and ask how easily luck could explain the difference.

    python compare.py results/v1.json results/v2.json
"""

import json
import random
import sys
from collections import defaultdict
from pathlib import Path

SHUFFLES = 10_000


def share_by_case(results):
    """Return {case id: share of correct runs}. The runs of one case are not independent, so each case counts once."""
    runs = defaultdict(list)
    for r in results:
        runs[r["id"]].append(r["correct"])
    return {case: sum(values) / len(values) for case, values in runs.items()}


def luck(differences, shuffles=SHUFFLES, seed=0):
    """Return how often random signs give a mean difference at least as large as the real one (a permutation test).

    If the two versions were equally good, "B better by 1" and "A better by 1" would be equally likely for each case.
    So we flip each sign at random many times, and count how often the result looks as extreme as ours.
    """
    rng = random.Random(seed)
    real = abs(sum(differences))
    extreme = sum(abs(sum(d * rng.choice((-1, 1)) for d in differences)) >= real - 1e-9 for _ in range(shuffles))
    return (extreme + 1) / (shuffles + 1)


def compare(results_a, results_b):
    a, b = share_by_case(results_a), share_by_case(results_b)
    if a.keys() != b.keys():
        raise ValueError("the two files do not have the same cases")
    differences = {case: b[case] - a[case] for case in a}
    return {
        "a": sum(a.values()) / len(a),
        "b": sum(b.values()) / len(b),
        "better": sorted(case for case, d in differences.items() if d > 0),
        "worse": sorted(case for case, d in differences.items() if d < 0),
        "luck": luck(list(differences.values())),
    }


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python compare.py A.json B.json")
    files = [json.loads(Path(name).read_text()) for name in sys.argv[1:]]
    result = compare(files[0]["results"], files[1]["results"])
    print(f"A: {result['a']:.0%}   B: {result['b']:.0%}   difference: {(result['b'] - result['a']) * 100:+.0f} points")
    print(f"B is better in {len(result['better'])} cases:", ", ".join(result["better"]) or "none")
    print(f"B is worse in {len(result['worse'])} cases:", ", ".join(result["worse"]) or "none")
    print(f"luck alone gives a difference this large in {result['luck']:.1%} of the shuffles")


if __name__ == "__main__":
    main()
