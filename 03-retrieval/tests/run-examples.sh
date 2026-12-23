#!/usr/bin/env bash
# Runs the examples of this topic against the real models of the sourced profile, and grades the challenge solution.
# It starts the database when it is not running, and replaces the stored chunks.
set -euo pipefail

cd "$(dirname "$0")/.."

run() {
  echo
  echo "=== $*"
  "$@"
}

run docker compose up -d --wait
# shellcheck source=/dev/null
source database.sh

docker compose exec -T db psql -U learner -d retrieval < 00-prerequisites/examples/first-vectors.sql

cd examples
run python3 similarity.py
run python3 chunks.py
for strategy in size section; do
  run python3 store.py "$strategy"
  run python3 measure.py
done
run python3 search.py "When do I get my cash back?"
run python3 search.py --method hybrid "What does SHP-017 mean?"
run python3 ../02-intermediate/challenges/policy-search/check.py ../02-intermediate/solutions/policy-search/policy_search.py
run python3 ask.py
run python3 evidence.py
run python3 measure_answers.py --runs 1
