#!/usr/bin/env bash
# Runs the examples of this topic. Only compare_tasks.py calls the model of the sourced profile.
set -euo pipefail

cd "$(dirname "$0")/../examples"

run() {
  echo
  echo "=== $*"
  "$@"
}

run python3 access.py
run python3 access.py --sandbox
run python3 check_agents_file.py agents-file/before.md agents-file/shop || echo "(problems are expected here)"
run python3 check_agents_file.py agents-file/shop/AGENTS.md agents-file/shop
run python3 compare_tasks.py
run python3 mutate.py coupons/coupons.py coupons/weak_tests.py
run python3 mutate.py coupons/coupons.py coupons/strong_tests.py
run python3 mutate.py review/after/shipping.py review/after/test_shipping.py
run python3 ../02-intermediate/challenges/loyalty-points/check.py ../02-intermediate/solutions/loyalty-points/test_review.py
