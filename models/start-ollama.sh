#!/usr/bin/env bash
# Starts Ollama with settings that keep memory use low and prompts on this computer. Stop it with Ctrl+C.
set -euo pipefail

# No cloud models: every prompt stays on this computer.
export OLLAMA_NO_CLOUD=1
# The chat model and the embedding model are never in memory at the same time.
export OLLAMA_MAX_LOADED_MODELS=1
# One request at a time: each parallel request would need its own context in memory.
export OLLAMA_NUM_PARALLEL=1
# Context window in tokens. A larger window needs more memory.
export OLLAMA_CONTEXT_LENGTH="${OLLAMA_CONTEXT_LENGTH:-4096}"
# Free the memory after two minutes without requests.
export OLLAMA_KEEP_ALIVE="${OLLAMA_KEEP_ALIVE:-2m}"

exec ollama serve
