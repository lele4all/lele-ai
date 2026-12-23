#!/usr/bin/env bash
# Runs every example of this topic against the real model of the sourced profile, then grades the challenge solution.
# Answers vary, so this checks that the examples finish, not what they say. The challenge checker does grade the answers.
set -euo pipefail

cd "$(dirname "$0")/.."

run() {
  echo
  echo "=== $*"
  "$@"
}

run 00-prerequisites/examples/check-setup.sh
run 00-prerequisites/examples/http-and-json.sh
run 01-beginner/examples/first-call.sh
for name in messages tokens cost variation; do
  run python3 "01-beginner/examples/$name.py"
done
for name in structured_output tool_calls streaming retries providers; do
  run python3 "02-intermediate/examples/$name.py"
done
if [[ "$LLM_PROFILE" == ollama ]]; then
  run env LLM_ADAPTER=ollama-native python3 02-intermediate/examples/providers.py
fi

results=$(mktemp)
trap 'rm -f "$results"' EXIT
python3 02-intermediate/solutions/order-intake/intake.py \
  02-intermediate/challenges/order-intake/messages.json > "$results"
run python3 02-intermediate/challenges/order-intake/check.py "$results"
