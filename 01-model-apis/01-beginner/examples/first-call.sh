#!/usr/bin/env bash
# Your first call to a model: one HTTP request with a JSON body.
set -euo pipefail

# LLM_REASONING_EFFORT=none makes a small model answer directly instead of reasoning first.
body=$(cat <<JSON
{
  "model": "$LLM_MODEL",
  "reasoning_effort": "$LLM_REASONING_EFFORT",
  "max_completion_tokens": 100,
  "messages": [
    {"role": "user", "content": "In one short sentence, what is a sticker?"}
  ]
}
JSON
)

curl --silent --show-error --fail-with-body "$LLM_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $LLM_API_KEY" \
  -d "$body" | python3 -m json.tool
