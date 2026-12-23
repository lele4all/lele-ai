# Models

Everything the lessons need to reach a language model: one profile per kind of provider, a pinned Ollama version, and
the check that decides which model the lessons use ([ADR-0003](../docs/adr/0003-local-models-and-provider-profiles.md)).

## Profiles

A profile is a shell file that sets environment variables. Lessons read these variables, so the same code works with any
server that accepts the Chat Completions format.

| Variable | Meaning |
| --- | --- |
| `LLM_BASE_URL` | Address of the server |
| `LLM_API_KEY` | Key for a hosted provider; Ollama ignores it |
| `LLM_MODEL` | Model name |
| `LLM_EMBEDDING_MODEL` | Embedding model, used from [`03-retrieval`](../03-retrieval/README.md) on |
| `LLM_REASONING_EFFORT` | `none` turns reasoning off in local models that support it; empty leaves the field out |

| Profile | Use | Cost |
| --- | --- | --- |
| [`ollama.sh`](ollama.sh) | Default: a small open model on your computer | Free, no account |
| [`hosted.sh.example`](hosted.sh.example) | Optional: copy it to `hosted.sh` and fill in a provider | Can cost money; set a spending limit first |

## Start the local model

On Linux or WSL2 (x86-64), from the repository root:

```bash
models/install-ollama.sh
export PATH="$HOME/.local/bin:$PATH"
models/start-ollama.sh
```

[`start-ollama.sh`](start-ollama.sh) turns off Ollama's cloud models, so prompts stay on your computer, and keeps one
model in memory at a time. In a second terminal:

```bash
export PATH="$HOME/.local/bin:$PATH"
source models/ollama.sh
ollama pull "$LLM_MODEL"
```

[`03-retrieval`](../03-retrieval/README.md) also needs the embedding model: `ollama pull "$LLM_EMBEDDING_MODEL"`.

## Memory

What counts is the memory that is **free** while you study, not the memory installed. Plan for about 4 GB free. These peaks
were measured on Linux without a GPU, with a 4,096-token context:

| Part | Memory |
| --- | --- |
| Chat model, `qwen3.5:2b-q4_K_M` | 2.5 GB |
| Embedding model, `qwen3-embedding:0.6b` | 1.2 GB, but never at the same time as the chat model |
| Docker engine and an idle PostgreSQL with pgvector | about 0.2 GB |

WSL2 needs memory too. On a 16 GB Windows laptop with a few applications open, the available memory changed like this:

| Moment | Available in Windows |
| --- | --- |
| WSL2 stopped | 6.7 GB |
| Ubuntu running, no model | 4.8 GB |
| Lowest point during the model check | 1.5 GB |

So on Windows, plan for about 6 GB available before WSL2 starts. Docker Desktop was closed in that measurement, and it needs
more. Check before you start: open Task Manager and read *Available* under *Performance → Memory*, or run `free -h` on Linux.

If memory is short:

- Close the browser tabs and applications you do not need, and stop clusters and containers from other lessons.
- Run `ollama stop "$LLM_MODEL"` to free the model's memory at once. It is freed anyway after two minutes without use.
- On WSL2, set a limit such as `memory=5GB` under `[wsl2]` in
  [`.wslconfig`](https://learn.microsoft.com/en-us/windows/wsl/wsl-config), then run `wsl --shutdown`. The limit applies to
  everything in WSL2, so raise it again for lessons that need more.
- Use a hosted provider instead. It needs almost no memory, but it can cost money.

`ollama ps` can show less memory than the model really uses, so do not rely on it to size your computer.

## The model check

[`check-models.py`](check-models.py) runs the 40 short tasks in [`tasks.json`](tasks.json) and grades them with plain
rules: 14 structured outputs, 14 tool choices, and 12 answers from a given text, four of which the text does not contain.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r models/requirements.txt
python3 models/check-models.py --runs 5
```

A model passes with at least 90% correct runs and a median answer time under 30 seconds, while the model
server stays under 2.5 GB. The `model-check` workflow runs
the same check on GitHub. The results are recorded in ADR-0003.
