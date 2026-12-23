#!/usr/bin/env bash
# Runs the examples of this topic against the real model of the sourced profile, and grades the challenge
# solution and the guided project.
set -euo pipefail

cd "$(dirname "$0")/../examples"

run() {
  echo
  echo "=== $*"
  "$@"
}

run python3 ../00-prerequisites/examples/check_tools.py
run python3 agent.py
run python3 agent.py "How much did the product of my order 1042 cost?"
run python3 compare_tools.py 3
run python3 limits.py
run python3 mcp_client.py
run python3 injection.py
run python3 approval.py <<< no
run python3 ../02-intermediate/challenges/order-helper/check.py ../02-intermediate/solutions/order-helper/order_helper.py
run ../02-intermediate/guided-project/tests/run-with-model.sh
