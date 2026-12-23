# lele-ai

**lele-ai = Let's Learn AI.**

lele-ai helps software developers build, test, and secure applications that use language models, and explain their
choices in technical interviews. You will call a model from code, measure its answers, ground them in documents, and let
it use tools safely, step by step, until you build an assistant for the LeLe Shop.
Every topic includes hands-on exercises, challenges, and interview questions that focus on understanding *why*, not
memorizing prompts.

*Learn by doing. Build by practicing. Grow by sharing.*

Part of [LeLe (Let's Learn)](https://github.com/lele4all/lele-playground). Start at the playground if you are new to LeLe.

## Who is it for

- **Developers** who need to add a language model to a real application and keep it reliable.
- **Students and career changers** who finished [`lele-docker`](https://github.com/lele4all/lele-docker) and want the next step.
- **Professionals preparing for interviews** who need to explain retrieval, agents, and evaluation with confidence.

You need basic Python, the command line, Git, and Docker. For the last three, start with
[`lele-docker`](https://github.com/lele4all/lele-docker). This repository does not teach how models are trained.

## Topics

Work through the topics in order. Each topic has its own levels, from `00-prerequisites` to `05-real-world-projects`,
and skips the levels that do not apply ([ADR-0001](docs/adr/0001-scope-topics-and-levels.md)).

| Topic | What you will learn |
| --- | --- |
| [`01-model-apis`](01-model-apis/README.md) | Messages, tokens, structured output, tool calls, and how to switch providers |
| [`02-evaluation`](02-evaluation/README.md) | Datasets, automatic checks, baselines, and tests that need no model |
| [`03-retrieval`](03-retrieval/README.md) | Embeddings, PostgreSQL with pgvector, answers with citations, and how to measure retrieval |
| [`04-agents-and-tools`](04-agents-and-tools/README.md) | The agent loop, tool design, MCP, prompt injection, human approval, and the guided project |
| [`05-ai-assisted-engineering`](05-ai-assisted-engineering/README.md) | Working with coding agents: instructions, tasks, review, and verification |

Start with [`01-model-apis`](01-model-apis/README.md). Every topic has its levels `00` to `02`.
Progress is shown by level, not by maturity labels:

| Topic | 00 | 01 | 02 | 03 | 04 | 05 |
| --- | :-: | :-: | :-: | :-: | :-: | :-: |
| `01-model-apis` | ✅ | ✅ | ✅ | | | |
| `02-evaluation` | ✅ | ✅ | ✅ | | | |
| `03-retrieval` | ✅ | ✅ | ✅ | | | |
| `04-agents-and-tools` | ✅ | ✅ | ✅ | | | |
| `05-ai-assisted-engineering` | ✅ | ✅ | ✅ | | | |

Legend: ✅ available · 🚧 in progress · blank: not started.

## Learning environment

Levels `00` to `02` are designed to run on your own computer, for free, with **no account**
([ADR-0003](docs/adr/0003-local-models-and-provider-profiles.md)).

| What | Setup |
| --- | --- |
| Model | A small open model served by [Ollama](models/README.md); hosted providers are optional |
| Tools | Python 3 (3.11 or newer from `04-agents-and-tools` on), Docker |
| Database | PostgreSQL with pgvector, in a container |
| Memory | About 4 GB free while you study, or 6 GB before WSL2 starts on Windows ([how to check](models/README.md#memory)) |
| Platform | Linux and Windows with WSL2; macOS is best effort |

The default model, Qwen3.5 2B, was chosen by the [model check](models/README.md#the-model-check).

## Interview preparation

Each finished topic has an `interview/` folder with questions, the reasoning behind good answers, and likely follow-up questions.
Start with [Model APIs](01-model-apis/interview/README.md), [Evaluation](02-evaluation/interview/README.md),
[Retrieval](03-retrieval/interview/README.md), [Agents and tools](04-agents-and-tools/interview/README.md), and
[AI-assisted engineering](05-ai-assisted-engineering/interview/README.md).

## Decisions

Decisions specific to this repository are recorded in [docs/adr/](docs/adr/README.md).
Ecosystem-wide decisions live in [lele-playground](https://github.com/lele4all/lele-playground/tree/main/docs/adr).

## Contributing

Questions and ideas are welcome in [Discussions](https://github.com/lele4all/lele-playground/discussions), and problems in issues.
Pull requests are welcome too: fix a typo or a broken command directly, and open an issue first for a new lesson or exercise.
See the [contribution guide](https://github.com/lele4all/.github/blob/main/CONTRIBUTING.md).
AI coding agents should read [AGENTS.md](AGENTS.md).

## License

- Code: [MIT License](LICENSE)
- Educational content and documentation: [Creative Commons Attribution 4.0 International](LICENSE-DOCS)

Models are downloaded separately and keep their own licenses.

## Trademarks

lele-ai is an independent, open-source learning project. It is not affiliated with, sponsored by, or endorsed by any
model provider or tool vendor. Product names belong to their owners and are used here only to describe what the lessons use.
