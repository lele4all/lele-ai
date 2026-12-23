# 00 — Prerequisites

Start a PostgreSQL that can compare vectors, and write your first search by distance, with numbers small enough to check by hand.

## Learning objectives

By the end of this level you will be able to:

- Start, check, and stop PostgreSQL with pgvector in a container.
- Create a vector column and order rows by distance.
- Say what a dimension is, and why the size of a vector matters.

## Expected outcome

The database is healthy, and a query returns the mug before the hoodie because its vector is closer.

## Prerequisites

- [`02-evaluation`](../../02-evaluation/README.md), levels 00 to 02.
- Docker with Compose. Start with [`lele-docker`](https://github.com/lele4all/lele-docker) if you need it.
- Basic SQL: `SELECT`, `INSERT`, `ORDER BY`.
- About 1 GB of free disk for the image and the embedding model, and `models/requirements.txt` installed again, because it now has the
  PostgreSQL driver.

## Estimated time

45–60 minutes, plus the downloads.

## Lessons

| # | Lesson | Time |
| --- | --- | --- |
| 1 | [PostgreSQL with pgvector](01-postgresql-with-pgvector.md) | 40 min |

The exercise, with its solution, is in [exercises/](exercises/README.md).
