#!/usr/bin/env bash
# Reads one HTTP exchange and two errors. No text is generated, so every answer is immediate.
set -euo pipefail

echo "--- the full exchange"
# Lines with > were sent, lines with < were received.
curl --silent --verbose "$LLM_BASE_URL/models/$LLM_MODEL" 2>&1 | grep -E '^[<>]|^\{"'

echo "--- one field of the JSON body"
curl --silent "$LLM_BASE_URL/models/$LLM_MODEL" | python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])'

echo "--- a model that does not exist"
curl --silent --write-out '\nstatus: %{http_code}\n' "$LLM_BASE_URL/models/no-such-model"

echo "--- a body that is not valid JSON"
curl --silent --write-out '\nstatus: %{http_code}\n' "$LLM_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" -d '{"model": '
