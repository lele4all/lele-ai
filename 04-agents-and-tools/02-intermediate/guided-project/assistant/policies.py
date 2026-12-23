"""The policies of the shop: split them, store them, and find the passages for a question.

    python -m assistant.policies      # stores the documents. Run it again when a document changes
"""

import os
import re
from pathlib import Path

import psycopg

from assistant.model import embed

DOCUMENTS = Path(__file__).parents[4] / "03-retrieval" / "examples" / "documents"
# The catalog service is the source for products and prices. A second copy in a document would soon be wrong.
LEFT_OUT = {"products.md"}
BATCH = 16


def split(name, text):
    """One passage for each section, with the title of the document and the heading."""
    title, *sections = re.split(r"^## ", text, flags=re.MULTILINE)
    title = title.strip().removeprefix("# ")
    for section in sections:
        heading, body = section.split("\n", 1)
        yield f"{name}#{'-'.join(re.findall(r'\w+', heading.lower()))}", f"{title}: {heading}\n{body.strip()}"


def passages(folder=DOCUMENTS):
    return [p for path in sorted(folder.glob("*.md")) if path.name not in LEFT_OUT for p in split(path.stem, path.read_text())]


def as_vector(numbers):
    return "[" + ",".join(map(str, numbers)) + "]"


def store(connection, rows, embed=embed):
    """Replace all the passages in one transaction, so a question never finds half of them."""
    vectors = [v for start in range(0, len(rows), BATCH) for v in embed([text for _, text in rows[start : start + BATCH]])]
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute("DELETE FROM passages")
        cursor.executemany(
            "INSERT INTO passages (id, content, embedding) VALUES (%s, %s, %s)",
            [(id_, text, as_vector(vector)) for (id_, text), vector in zip(rows, vectors, strict=True)],
        )


def search(connection, question, limit=3, embed=embed):
    """Search by meaning and by words, and merge the two lists by position, as in 03-retrieval."""
    query = f"Instruct: Given a customer question, retrieve the shop policies that answer it\nQuery: {question}"
    return connection.execute(
        """
        WITH query AS (SELECT replace(plainto_tsquery('english', %(q)s)::text, '&', '|')::tsquery AS terms),
        meaning AS (
            SELECT id, row_number() OVER (ORDER BY embedding <=> %(v)s::vector, id) AS place
            FROM passages ORDER BY place LIMIT 10
        ),
        shared AS (
            SELECT id, row_number() OVER (ORDER BY ts_rank(words, terms) DESC, id) AS place
            FROM passages, query WHERE words @@ terms ORDER BY place LIMIT 10
        )
        SELECT p.id, p.content FROM passages p LEFT JOIN meaning USING (id) LEFT JOIN shared USING (id)
        WHERE meaning.id IS NOT NULL OR shared.id IS NOT NULL
        ORDER BY coalesce(1.0 / (60 + meaning.place), 0) + coalesce(1.0 / (60 + shared.place), 0) DESC, p.id LIMIT %(n)s
        """,
        {"q": question, "v": as_vector(embed([query])[0]), "n": limit},
    ).fetchall()


def main():
    rows = passages()
    with psycopg.connect(os.environ["DATABASE_URL"], connect_timeout=5) as connection:
        store(connection, rows)
    print(f"stored {len(rows)} passages")


if __name__ == "__main__":
    main()
