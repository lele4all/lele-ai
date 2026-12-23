# Set up the local model

The lessons use a small open model that runs on your computer. It costs nothing, needs no account, and your prompts never
leave the machine.

## Learning objectives

- Install Ollama and download the default model.
- Load a profile and explain what it sets.
- Check the setup, and free the memory when you finish.

## Explanation

```mermaid
flowchart LR
  P["Profile<br/>models/ollama.sh"] -- "address, key, model name" --> C["Your code"]
  C -- "HTTP request with JSON" --> S["Ollama<br/>127.0.0.1:11434"]
  S --> M["Model<br/>Qwen3.5 2B"]
```

| Piece | What it does |
| --- | --- |
| **Model** | A large file of numbers that, given some text, computes which text is likely to come next |
| **Ollama** | A server program. It loads the model into memory and answers HTTP requests |
| **Profile** | A shell file that sets the address, the key, and the model name as environment variables |

Your code only knows the variables. To use another model or another provider, you load another profile and change no code.
You will rely on that in [02 — Intermediate](../02-intermediate/README.md).

**A small model makes mistakes.** The default model has about 2 billion parameters, and hosted models are much larger. It is
a good teacher for that reason: you will see errors that a large model also makes, only less often, and learn to handle them.

## Example

Run everything from the root of this repository.

### 1. Install Ollama

```bash
git clone https://github.com/lele4all/lele-ai.git && cd lele-ai
models/install-ollama.sh
```

The script installs a pinned version under `~/.local` and checks its checksum. It does not need `sudo`.

### 2. Start the server

Use this terminal only for the server, and leave it open:

```bash
export PATH="$HOME/.local/bin:$PATH"
models/start-ollama.sh
```

### 3. Download the model

In a **second** terminal, in the same folder:

```bash
export PATH="$HOME/.local/bin:$PATH"
source models/ollama.sh
ollama pull "$LLM_MODEL"
```

`source` matters: it runs the file in your current shell, so the variables stay set. Running `bash models/ollama.sh` would
set them in a new shell that ends at once.

### 4. Install the Python client

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r models/requirements.txt
```

### 5. Check everything

```bash
01-model-apis/00-prerequisites/examples/check-setup.sh
```

```text
Profile:  ollama (http://127.0.0.1:11434/v1)
Model:    qwen3.5:2b-q4_K_M is available
Client:   openai 3.75.0
Ready.
```

The client is named `openai` because that company published the format first. Here it talks only to your computer: the
address comes from the profile.

### Each time you study

```bash
models/start-ollama.sh                                  # terminal 1
source models/ollama.sh && source .venv/bin/activate    # terminal 2
```

The model leaves the memory after two minutes without requests. To free it at once, run `ollama stop "$LLM_MODEL"`. Press
`Ctrl+C` in terminal 1 to stop the server.

## Common mistakes

- **`LLM_BASE_URL: is not set`.** Each new terminal needs `source models/ollama.sh`.
- **`The model server does not answer`.** The server in terminal 1 is not running.
- **`ollama: command not found`.** Add `~/.local/bin` to `PATH`, as in step 2.
- **Everything becomes slow.** The computer is probably out of memory. See [Memory](../../models/README.md#memory).

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--set-up-the-local-model).

## Further reading

- [Ollama documentation](https://github.com/ollama/ollama/tree/main/docs)
- [ADR-0003: why this model and this format](../../docs/adr/0003-local-models-and-provider-profiles.md)
