# Your first call

Before you use a library, make one call by hand. Everything a library does later is this request with more comfort.

## Learning objectives

- Send a message to a model with `curl`.
- Find the answer, the stop reason, and the token counts in the response.

## Explanation

The lessons use the **Chat Completions** format. OpenAI published it, and many other servers accept it too, Ollama included. One
request has these parts:

| Field | Meaning |
| --- | --- |
| `model` | Which model answers |
| `messages` | The conversation, as a list. Each message has a `role` and a `content` |
| `max_completion_tokens` | The most the model may write. Always set it: it limits the time and the cost |
| `reasoning_effort` | `none` tells the local model to answer directly instead of reasoning first |

## Example

The script is [`examples/first-call.sh`](examples/first-call.sh):

```bash
01-model-apis/01-beginner/examples/first-call.sh
```

It sends this body to `$LLM_BASE_URL/chat/completions`:

```json
{
  "model": "qwen3.5:2b-q4_K_M",
  "reasoning_effort": "none",
  "max_completion_tokens": 100,
  "messages": [
    {"role": "user", "content": "In one short sentence, what is a sticker?"}
  ]
}
```

```text
{
    "id": "chatcmpl-HRLPPWWCAHNMG55ABHIHFR7I56",
    "object": "chat.completion",
    "created": 1798031698,
    "model": "qwen3.5:2b-q4_K_M",
    "system_fingerprint": "fp_ollama",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "A small, often adhesive paper decoration applied to objects or surfaces."
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 22,
        "prompt_tokens_details": {
            "cached_tokens": 0
        },
        "completion_tokens": 14,
        "total_tokens": 36
    }
}
```

Three parts matter in almost every program:

| Path | What it tells you |
| --- | --- |
| `choices[0].message.content` | The answer |
| `choices[0].finish_reason` | Why the model stopped. `stop`: it finished. `length`: it reached your limit, so the answer is **cut** |
| `usage` | How many tokens you sent and received. Hosted providers charge for both |

### What reasoning does to a small limit

Without `reasoning_effort`, this model writes its reasoning first. With the same limit of 100 tokens, the result was (shortened):

```text
"message": {"role": "assistant", "content": "", "reasoning": "Thinking Process:\n\n1.  **Analyze the Request:** ..."},
"finish_reason": "length"
```

The answer is **empty**, and all 100 tokens were used. A program that reads only `content` would show nothing and report no
error. Check `finish_reason`.

## Common mistakes

- **Ignoring `finish_reason`.** A cut answer looks like a normal one.
- **Forgetting the limit.** A model that repeats itself then writes until some other limit stops it.
- **Trusting the content.** The model writes likely text, not checked facts.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--your-first-call).

## Further reading

- [Ollama: OpenAI compatibility](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx), with the fields it supports
