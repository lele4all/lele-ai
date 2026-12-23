"""Grade the tests that you wrote during the review.

    python check.py your_tests.py

It runs them against a correct version, and against six versions that have one defect each.
"""

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOLUTION = HERE.parents[1] / "solutions" / "loyalty-points"
VERSIONS = sorted((SOLUTION / "one-defect-each").glob("points_*.py"))


def run(tests, version):
    """Return "pass", "fail", or "error" when the tests did not run at all."""
    with tempfile.TemporaryDirectory() as folder:
        Path(folder, "points.py").write_text(version.read_text())
        Path(folder, "test_review.py").write_text(Path(tests).read_text())
        command = [sys.executable, "-B", "-m", "unittest", "test_review"]
        try:
            done = subprocess.run(command, cwd=folder, capture_output=True, text=True, timeout=30)
        except subprocess.TimeoutExpired:
            return "error"
    if "\nRan 0 tests" in done.stderr or "_FailedTest" in done.stderr:
        return "error"
    return "pass" if done.returncode == 0 else "fail"


def grade(tests):
    """Return the result with the correct version, and the numbers of the defects that were found."""
    correct = run(tests, SOLUTION / "points.py")
    return correct, [number for number, version in enumerate(VERSIONS, 1) if run(tests, version) == "fail"]


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python check.py your_tests.py")
    correct, found = grade(sys.argv[1])
    if correct == "error":
        sys.exit("FAIL: your tests did not run. Try them with python -m unittest first.")
    if correct == "fail":
        sys.exit("FAIL: your tests refuse a correct version. Compare them with request.md again.")
    print(f"defects found: {len(found)} of {len(VERSIONS)}")
    if len(found) < len(VERSIONS):
        sys.exit("FAIL: read request.md again, one rule at a time.")
    print("PASS")


if __name__ == "__main__":
    main()
