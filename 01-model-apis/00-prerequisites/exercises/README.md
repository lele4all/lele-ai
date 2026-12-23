# Exercises — 00 Prerequisites

One exercise per lesson. Try each one before you open the solution.

## Exercise 1 — Set up the local model

Lesson: [Set up the local model](../01-set-up-the-local-model.md)

1. Open a new terminal and run `check-setup.sh` without loading the profile. What does it say?
2. Load the profile and run it again. Then print the model name from the environment.
3. Which file stops you from committing a hosted provider's key by accident? Find the line.

<details>
<summary>Solution</summary>

```bash
01-model-apis/00-prerequisites/examples/check-setup.sh   # LLM_BASE_URL: is not set. Run: source models/ollama.sh
source models/ollama.sh && source .venv/bin/activate
01-model-apis/00-prerequisites/examples/check-setup.sh   # Ready.
echo "$LLM_MODEL"                                        # qwen3.5:2b-q4_K_M
grep -n hosted .gitignore
```

- **1.** Environment variables belong to one shell. A new terminal starts without them.
- **3.** `.gitignore` lists `models/hosted.sh`, the copy that would hold a real key.

</details>

## Exercise 2 — HTTP and JSON

Lesson: [HTTP and JSON check](../02-http-and-json-check.md)

1. Send a `POST` to `$LLM_BASE_URL/chat/completions` with a body that has only the model name. Which status do you get, and who
   must fix it?
2. Run the same command with `--fail-with-body`, then print `$?`. What changed?
3. A provider answers `429`. Is your request wrong?

<details>
<summary>Solution</summary>

```bash
curl --silent --write-out '\nstatus: %{http_code}\n' "$LLM_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" -d "{\"model\": \"$LLM_MODEL\"}"
curl --silent --fail-with-body "$LLM_BASE_URL/chat/completions" \
  -H "Content-Type: application/json" -d "{\"model\": \"$LLM_MODEL\"}"
echo "$?"
```

- **1.** `400`: you must fix it, because the messages are missing. Sending the same request again would fail again.
- **2.** The body is the same, but `curl` now ends with exit code `22`, so a script can stop.
- **3.** Not necessarily. The request can be valid and simply too early. Wait, using `Retry-After` when the server sends it. If it
  never stops, check the limits and the credit of your account.

</details>
