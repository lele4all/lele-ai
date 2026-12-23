"""Store the chunks and their vectors in PostgreSQL.

    python store.py section      # or: python store.py size
"""

import os
import sys

import psycopg

from chunks import STRATEGIES, split_all

# The vector size belongs to the embedding model. Another model needs another table.
DIMENSIONS = 1024

SCHEMA = f"""
CREATE EXTENSION IF NOT EXISTS vector;
DROP TABLE IF EXISTS chunks;
CREATE TABLE chunks (
    id text PRIMARY KEY,
    content text NOT NULL,
    embedding vector({DIMENSIONS}) NOT NULL,
    words tsvector GENERATED ALWAYS AS (to_tsvector('english', content)) STORED
);
CREATE INDEX ON chunks USING gin (words);
"""


def connect():
    try:
        return psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5)
    except KeyError:
        raise SystemExit("DATABASE_URL is not set. Run: source 03-retrieval/database.sh") from None


def to_sql(vector):
    """pgvector reads a vector as text: [0.1,0.2,0.3]"""
    return "[" + ",".join(map(str, vector)) + "]"


def store(connection, chunks, vectors):
    """Replace the table. A question must never find half of the old chunks and half of the new ones."""
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(SCHEMA)
        cursor.executemany(
            "INSERT INTO chunks (id, content, embedding) VALUES (%s, %s, %s)",
            [(chunk.id, chunk.text, to_sql(vector)) for chunk, vector in zip(chunks, vectors, strict=True)],
        )


def main():
    strategy = sys.argv[1] if len(sys.argv) > 1 else "section"
    if strategy not in STRATEGIES:
        sys.exit(f"Choose one of: {', '.join(STRATEGIES)}")

    from embeddings import embed

    chunks = split_all(strategy)
    vectors = embed([chunk.text for chunk in chunks])
    with connect() as connection:
        store(connection, chunks, vectors)
    print(f"stored {len(chunks)} chunks, split by {strategy}")


if __name__ == "__main__":
    main()
