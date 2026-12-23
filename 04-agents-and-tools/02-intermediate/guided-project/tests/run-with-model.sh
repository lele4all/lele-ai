#!/usr/bin/env bash
# Starts everything, sends the golden questions to the assistant with the model of the sourced profile, and stops the assistant.
# It leaves the containers running. It replaces the stored passages, and adds a few drafts.
set -euo pipefail

cd "$(dirname "$0")/.."
docker compose up -d --build --wait
# shellcheck source=/dev/null
source settings.sh
python3 -m assistant.policies

python3 -m uvicorn assistant.main:app --port 8080 &
assistant=$!
trap 'kill "$assistant"' EXIT
for _ in $(seq 1 30); do
  curl -fs http://127.0.0.1:8080/openapi.json > /dev/null && break
  sleep 1
done
python3 measure.py
