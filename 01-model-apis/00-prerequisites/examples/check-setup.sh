#!/usr/bin/env bash
# Checks that everything the lessons need is ready. Run it from the repository root, after: source models/ollama.sh
set -euo pipefail

: "${LLM_BASE_URL:?is not set. Run: source models/ollama.sh}"

echo "Profile:  $LLM_PROFILE ($LLM_BASE_URL)"

models=$(curl --silent --show-error --fail --max-time 5 \
  -H "Authorization: Bearer $LLM_API_KEY" "$LLM_BASE_URL/models") || {
  echo "The model server does not answer. Start it in another terminal: models/start-ollama.sh" >&2
  exit 1
}

if python3 -c 'import json, sys; sys.exit(sys.argv[1] not in [m["id"] for m in json.load(sys.stdin)["data"]])' \
  "$LLM_MODEL" <<< "$models"; then
  echo "Model:    $LLM_MODEL is available"
else
  echo "The model $LLM_MODEL is missing. Download it: ollama pull $LLM_MODEL" >&2
  exit 1
fi

python3 -c 'import openai; print("Client:   openai", openai.__version__)' || {
  echo "The Python client is missing. Activate the virtual environment, then: pip install -r models/requirements.txt" >&2
  exit 1
}
echo "Ready."
