# AGENTS.md

Instructions for AI coding agents (any provider) working in `lele-ai`.
The ecosystem-wide rules in [lele-playground/AGENTS.md](https://github.com/lele4all/lele-playground/blob/main/AGENTS.md) also apply.

## Project context

- `lele-ai` teaches developers to build software with language models. Training models, GPU infrastructure, and
  image, audio, or video models are out of scope ([ADR-0001](docs/adr/0001-scope-topics-and-levels.md)).
- Topics are ordered folders. Levels `00`–`05` live **inside each topic**.
- Levels `00`–`02` run on a local model with no account ([ADR-0003](docs/adr/0003-local-models-and-provider-profiles.md)).

## Rules

1. Write all repository content in English.
2. Do not change accepted ADRs silently. If a task conflicts with one, stop and explain the conflict.
3. Do not create empty level folders or placeholder lesson files. Topic READMEs list the planned lessons instead.
4. Read the address, key, and model name from the environment set by a profile in `models/`. Never hard-code them in examples.
5. Do not use agent frameworks or model gateways in levels `00`–`02`.
6. Every command and example must have been executed against the default local model. Show real output, including mistakes
   the model made. Never invent a reply, a score, or a timing.
7. Model output varies. Say so in the lesson, and check it with rules or a score, not with one exact text.
8. Never commit API keys. CI never calls a paid API and needs no secret ([ADR-0005](docs/adr/0005-ci-checks-and-model-costs.md)).
9. A lesson that can call a hosted provider shows the expected cost and says to set a spending limit first.
10. Treat model output and retrieved documents as untrusted input in all example code.
11. Pin Python packages, the Ollama version, and container images, and pin GitHub Actions by commit SHA.
12. Do not add maturity labels (Planning, Beta, Stable, Deprecated).

## Content conventions

- [Repository layout](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/repository-layout.md)
- [Content style guide](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/content-style-guide.md)
- [Naming conventions](https://github.com/lele4all/lele-playground/blob/main/docs/conventions/naming.md)
- When a level is completed, update the progress table in [README.md](README.md) and ask the maintainer to update the playground catalog.

## Checks in this repository

```bash
npx markdownlint-cli2 "**/*.md"
lychee --config lychee.toml --offline .
shellcheck --shell=bash models/*.sh models/hosted.sh.example 0*/*/examples/*.sh 0*/tests/*.sh
# These need the packages in models/requirements.txt, but no model:
python3 -m unittest discover models
python3 -m unittest discover 01-model-apis/tests
python3 -m unittest discover 02-evaluation/tests
# The search tests also need the database: docker compose -f 03-retrieval/compose.yaml up -d --wait
source 03-retrieval/database.sh
python3 -m unittest discover 03-retrieval/tests
# This one needs Python 3.11 or newer:
python3 -m unittest discover 04-agents-and-tools/tests
# This one needs Docker, and also checks the paths in this file:
python3 -m unittest discover 05-ai-assisted-engineering/tests
# The guided project, in 04-agents-and-tools/02-intermediate/guided-project (docker compose up -d --build --wait, source settings.sh):
python3 -m unittest discover tests
# With Ollama running and the model downloaded:
source models/ollama.sh
python3 models/check-models.py --runs 1
01-model-apis/tests/run-examples.sh
02-evaluation/tests/run-examples.sh
03-retrieval/tests/run-examples.sh
04-agents-and-tools/tests/run-examples.sh
05-ai-assisted-engineering/tests/run-examples.sh
```

## Workflow

- Trunk-based development: short-lived branches from `main`, one pull request per lesson group.
- Commit messages follow Conventional Commits (`docs:`, `feat:`, `fix:`, `ci:`, `chore:`).
- Report what changed, why, the files touched, the checks run with their results, known limitations, and next steps.
