#!/usr/bin/env bash
# Runs the examples of this topic against the real model of the sourced profile, then applies the score thresholds.
# Each evaluation runs once here, to keep it short. The lessons use three runs.
set -euo pipefail

cd "$(dirname "$0")/.."

run() {
  echo
  echo "=== $*"
  "$@"
}

results=$(mktemp -d)
trap 'rm -rf "$results"' EXIT

run python3 examples/assistant.py
for prompt in v1 v2; do
  run python3 examples/run_eval.py --prompt "$prompt" --runs 1 --output "$results/$prompt.json"
done
run python3 examples/compare.py "$results/v1.json" "$results/v2.json"
run python3 examples/judge.py
run python3 02-intermediate/solutions/ticket-prompts/classify.py --runs 1
# Last, so that a low score does not hide the other results.
run python3 examples/gate.py "$results/v2.json"
