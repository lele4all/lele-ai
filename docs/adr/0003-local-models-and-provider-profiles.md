---
status: accepted
date: 2026-12-22
decision-makers: LeLe maintainer
---

# 0003 — Local models, provider profiles, and the phase 0 model check

## Context and Problem Statement

Levels `00`–`02` must run for free and without an account. That depends on a small open model being accurate and fast
enough on an ordinary computer without a GPU. Providers, models, and free tiers also change often: GitHub Models
[was retired on 30 July 2026](https://github.blog/changelog/2026-07-01-github-models-is-being-fully-retired-on-july-30-2026/).

## Decision Drivers

- Free and local first, with no account, key, or card.
- Lessons must not depend on one vendor.
- Learners should see the raw request before any abstraction.

## Considered Options

1. Ollama with a small open model by default, and any hosted provider through the same Chat Completions format.
2. A free hosted API by default.
3. A gateway library, such as LiteLLM, in front of every provider.

## Decision Outcome

Chosen option: **1**, with **`qwen3.5:2b-q4_K_M`** (Qwen3.5 2B, 4-bit, Apache 2.0) as the default model.

- A sourced profile in [`models/`](../../models/README.md) sets the address, key, and model. Lessons read only those variables.
- Ollama is pinned in `models/ollama.version` and started by `models/start-ollama.sh`: no cloud models, one model in memory
  at a time, one request at a time, and a 4,096-token context.
- Hosted providers are optional. No lesson requires one.
- **The memory budget is what a learner has free, not what is installed.** The maintainer's 16 GB laptop had 4.2 GB
  available with everyday applications open. The model server must therefore stay under 2.5 GB, which leaves room for
  Docker and PostgreSQL. The first plan named a 4B model and only asked for 16 GB installed.

### Phase 0 model check

[`check-models.py`](../../models/check-models.py) grades 40 tasks with plain rules. A model passes with at least 90% correct
runs, a median answer under 30 seconds, and a model server under 2.5 GB.

Results of the `model-check` workflow on 22 December 2026, on GitHub runners with 4 vCPUs and no GPU, Ollama 0.40.25. The
workflow ran twice ([first](https://github.com/lele4all/lele-ai/actions/runs/51173761665),
[second](https://github.com/lele4all/lele-ai/actions/runs/51179586802)), each time with five runs per task.

| Model | Download | Highest peak memory | Correct, first and second | Median answer | Slowest answer | Result |
| --- | --- | --- | --- | --- | --- | --- |
| `qwen3.5:2b-q4_K_M` | 1.9 GB | 2.46 GB | 196 and 191 of 200 | 2.2 s and 2.1 s | 4.1 s | **Pass** |
| `granite4.2:3b` | 2.2 GB | 3.19 GB | 188 and 187 of 200 | 3.9 s and 3.6 s | 38.8 s | Over the memory limit |
| `qwen3.5:4b` | 3.3 GB | 4.33 GB | 185 and 194 of 200 | 6.4 s and 10.4 s | 23.7 s | Over the memory limit |

All three models pass on accuracy and speed, and memory decides. The accuracy of the two Qwen models is too close to rank:
each one scored higher in one of the two checks.

Five more runs per task in a cloud container, limited to AVX2 instructions to resemble an older laptop, gave the default
model 196 of 200, with a median of 3.7 s and a peak of 2.46 GB.

**On the maintainer's laptop the default model passed too.** It is a 16 GB Windows laptop with an Intel Core i7-8550U and no
GPU in use, running Ollama in WSL2, on 23 December 2026. Five runs per task gave 195 of 200 correct, a median of 6.1 s, a slowest
answer of 16.9 s, and a peak of 2.46 GB. Windows had 4.8 GB available with Ubuntu running and fell to 1.5 GB during the
check. Docker Desktop was closed, so running the model and PostgreSQL together there is not measured yet.

- **The prompts were corrected before these runs, using failures of Qwen and Granite.** The first version gave an ambiguous
  instruction for questions the text does not answer, did not describe the categories, and did not forbid a currency symbol
  in prices. The 40 tasks and the thresholds did not change.
- **One run is not enough.** Two earlier single runs of the default model scored 40 and 37 of 40. Judge a model on repeated
  runs.
- **The memory margin is thin.** The default model peaked at 2.46 GB of the 2.5 GB allowed. A larger context would exceed it.
- The script grades accuracy and speed. The workflow reports the memory peak, and a person compares it with the limit.

### Limits of the shared format

- Ollama [supports a subset of the format](https://github.com/ollama/ollama/blob/main/docs/api/openai-compatibility.mdx).
  Version 0.40.25 does not support `tool_choice`, so lessons cannot force a tool call.
- Without a schema in the prompt and a `pattern` for the price, Qwen3.5 2B added a currency symbol to prices. Lessons
  validate every structured reply.
- Its [default context window is 4,096 tokens](https://github.com/ollama/ollama/blob/main/docs/faq.mdx), and the request cannot
  change it. Lessons stay below that size, because a larger window needs more memory.
- Some providers offer the format mainly for testing, as
  [Anthropic does](https://platform.claude.com/docs/en/cli-sdks-libraries/libraries/openai-sdk). The lesson on switching
  providers therefore also shows an adapter for a native SDK.

### Consequences

- Good, because a learner can start without giving anyone an email address or a card.
- Good, because the environment fits on a 16 GB computer that is also running everyday applications.
- Good, because a change of model or provider touches `models/` only.
- Bad, because small models make more mistakes. Lessons show and measure them.
- Bad, because the first download is about 3.7 GB: 1.8 GB for Ollama and 1.9 GB for the model.
