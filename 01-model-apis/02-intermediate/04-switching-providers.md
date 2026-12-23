# Switching providers: one format, its limits, and an adapter

Models, prices, and terms change every few months. If the provider's types are spread through your code, each change is a rewrite.
This lesson keeps the provider in one file.

## Learning objectives

- Change the model or provider with a profile, without a code change.
- Name what the shared format does not cover.
- Write an interface for your application and an adapter for each API.

## Explanation

There are two levels of independence:

| Level | How | Enough when |
| --- | --- | --- |
| **Shared format** | The same Chat Completions request, with another address, key, and model name | You use only common features |
| **Your own interface** | Your code calls `reply(...)`, and an adapter translates it for each provider | You need a provider's own features, or want to test without a model |

The shared format is a good start, and it has limits. Each server supports a part of it:

- Ollama [does not support `tool_choice`](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx), and a request
  cannot set the size of the context window.
- Anthropic describes its compatible endpoint as
  [mainly for testing](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk), not a long-term solution.
- An unsupported field can be refused, or **silently ignored**. The second is worse, because everything seems to work.

**The answers change too.** A prompt that works well with one model can fail with another. The code can switch in a minute; knowing that
the quality is still good needs an evaluation.

```mermaid
flowchart LR
  A[Application code] --> I["ChatModel<br/>reply(system, user, max_tokens)"]
  I --> C[ChatCompletionsModel]
  I --> N[OllamaNativeModel]
  C --> O[Ollama]
  C --> H[Hosted provider]
  N --> O
```

## Example

In [`examples/providers.py`](examples/providers.py), the application knows only these two types:

```python
@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    complete: bool


class ChatModel(Protocol):
    def reply(self, system: str, user: str, max_tokens: int) -> Reply: ...


def describe_product(model: ChatModel, name: str) -> Reply:
    return model.reply("You write for the LeLe Shop. Use one short sentence.", f"Describe the product: {name}", 60)
```

One adapter uses the shared format. The other uses Ollama's own API, so that you can practice with a second real API at no cost:

| | Chat Completions | Ollama's own API |
| --- | --- | --- |
| Path | `/v1/chat/completions` | `/api/chat` |
| Output limit | `max_completion_tokens` | `options.num_predict` |
| Turn reasoning off | `reasoning_effort: "none"` | `think: false` |
| Context window | Not possible | `options.num_ctx` |
| Input tokens | `usage.prompt_tokens` | `prompt_eval_count` |
| Stop reason | `choices[0].finish_reason` | `done_reason` |

```bash
python 01-model-apis/02-intermediate/examples/providers.py
LLM_ADAPTER=ollama-native python 01-model-apis/02-intermediate/examples/providers.py
```

```text
Reply(text='The LeLe mug is a stylish, modern vessel designed to keep your beverages warm and enhance every moment with its chic aesthetic.', input_tokens=37, output_tokens=26, complete=True)
Reply(text='The LeLe mug features a durable ceramic body with a playful, hand-painted design that makes your morning tea look like part of the art gallery on your table.', input_tokens=37, output_tokens=34, complete=True)
```

Both adapters counted the same 37 input tokens. The second one used a context window of 2,048 tokens, which the shared format could not
ask for.

Read the texts again, though. Nobody said that the mug is ceramic or hand-painted. If this text went into a shop, the shop would be
selling something it does not have. Give the model the real product data, and let a person review what customers will read.

### Try a hosted provider (optional)

**Cost:** one run of the first command sends about 40 tokens and receives at most 60, a tiny fraction of a cent at the
[example prices](../01-beginner/03-tokens-and-cost.md#estimate-the-cost). Still **set a spending limit first**: a bug in a loop costs much more than
one call. The provider may also require a minimum payment.

```bash
cp models/hosted.sh.example models/hosted.sh      # Git ignores the copy
# Edit models/hosted.sh with the address, key, and model from the provider's documentation
source models/hosted.sh
python 01-model-apis/02-intermediate/examples/providers.py
source models/ollama.sh                           # Back to the local model
```

This step was not run for this lesson, because the lessons need no account.

### Is your own interface worth it?

An interface is code you must maintain, and it can only offer what all its adapters support. For a small script, the profile is enough.
Write the interface when you have a second provider, or when you want tests that need no model. The second reason comes first in most
projects.

## Common mistakes

- **Returning the provider's response object from the adapter.** The dependency is back, in every caller.
- **Hiding differences that matter**, such as the context window. Make them settings of the adapter.
- **Switching the model without measuring the quality.**

## Exercise

Do [exercise 4](exercises/README.md#exercise-4--switching-providers).

## Further reading

- [Ollama API: generate a chat completion](https://github.com/ollama/ollama/blob/main/docs/api.md#generate-a-chat-completion)
- [ADR-0003: profiles and the limits of the shared format](../../docs/adr/0003-local-models-and-provider-profiles.md)
