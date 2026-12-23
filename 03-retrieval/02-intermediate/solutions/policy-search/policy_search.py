"""Reference solution: chunks with the exact code of the question come first, and the search by meaning fills the rest."""

import re

from embeddings import embed_question
from search import vector_search

CODE = re.compile(r"\b[A-Z]{3}-\d{3}\b")


def with_code(connection, codes, limit):
    rows = connection.execute(
        "SELECT id FROM chunks WHERE content ~ ANY(%s) ORDER BY id LIMIT %s", ([rf"\m{code}\M" for code in codes], limit)
    )
    return [row[0] for row in rows]


def search(connection, question, limit):
    codes = CODE.findall(question.upper())
    exact = with_code(connection, codes, limit) if codes else []
    by_meaning = [hit.id for hit in vector_search(connection, question, embed_question(question), limit)]
    return list(dict.fromkeys(exact + by_meaning))[:limit]
