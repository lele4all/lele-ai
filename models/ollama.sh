# Local profile (default): a small open model served by Ollama on this computer. No account, no cost.
# Use: source models/ollama.sh
# To try another local model: LLM_MODEL=granite4.2:3b source models/ollama.sh

export LLM_PROFILE=ollama
export LLM_BASE_URL=http://127.0.0.1:11434/v1
# Ollama ignores the key, but the client requires one. This is not a secret.
export LLM_API_KEY=local
export LLM_MODEL="${LLM_MODEL:-qwen3.5:2b-q4_K_M}"
# Turns texts into vectors for search. It is never in memory at the same time as the chat model.
export LLM_EMBEDDING_MODEL="${LLM_EMBEDDING_MODEL:-qwen3-embedding:0.6b}"
# Small models are slow when they reason before answering. Lessons turn that off unless they say otherwise.
export LLM_REASONING_EFFORT=none
