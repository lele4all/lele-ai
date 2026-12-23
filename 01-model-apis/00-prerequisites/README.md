# 00 — Prerequisites

Get a language model running on your own computer, and refresh the two things every model API is built on: HTTP and JSON.

## Learning objectives

By the end of this level you will be able to:

- Start and stop a small open model on your computer, and free its memory.
- Explain what a profile is and why the lessons never contain an address, a key, or a model name.
- Read an HTTP request and response, and tell a client error from a server error.

## Expected outcome

`check-setup.sh` prints `Ready.`, and you can say what each line of an HTTP exchange means.

## Prerequisites

- Linux, or Windows with WSL2.
- `git`, `curl`, `zstd`, and Python 3.10 or later with `venv`. On Ubuntu:
  `sudo apt-get update && sudo apt-get install -y git curl zstd python3-venv`
- About 4 GB of free memory, or 6 GB before WSL2 starts on Windows ([how to check](../../models/README.md#memory)), and
  about 5 GB of free disk.
- Basic Python: functions, dictionaries, and running a script.

You do not need an account, a key, or a GPU.

## Estimated time

1–2 hours, plus a download of about 3.7 GB.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [Set up the local model](01-set-up-the-local-model.md) | 45 min |
| 2 | [HTTP and JSON check](02-http-and-json-check.md) | 30 min |

Exercises, with solutions, are in [exercises/](exercises/README.md).
