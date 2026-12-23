"""Find the chunks that are closest to a question.

    python search.py "When do I get my cash back?"             # by meaning
    python search.py --method keyword "What does PAY-204 mean?"
    python search.py --method hybrid "What does PAY-204 mean?"
"""

import argparse
from dataclasses import dataclass

from store import connect, to_sql


@dataclass
class Hit:
    id: str
    content: str
    score: float


def vector_search(connection, question, vector, limit):
    """The nearest chunks by meaning. <=> is the cosine distance, so 1 minus it is the similarity."""
    rows = connection.execute(
        "SELECT id, content, 1 - (embedding <=> %(v)s::vector) FROM chunks ORDER BY embedding <=> %(v)s::vector, id LIMIT %(n)s",
        {"v": to_sql(vector), "n": limit},
    )
    return [Hit(*row) for row in rows]


def keyword_search(connection, question, vector, limit):
    """The chunks that share words with the question. One shared word is enough, and more words give a better rank."""
    rows = connection.execute(
        """
        WITH query AS (SELECT replace(plainto_tsquery('english', %(q)s)::text, '&', '|')::tsquery AS terms)
        SELECT id, content, ts_rank(words, terms) AS rank FROM chunks, query
        WHERE words @@ terms ORDER BY rank DESC, id LIMIT %(n)s
        """,
        {"q": question, "n": limit},
    )
    return [Hit(*row) for row in rows]


def merge(rankings, limit, k=60):
    """Reciprocal rank fusion: a chunk earns 1 / (k + position) in each list. It uses positions, because the scores of the
    two searches have different scales."""
    scores, hits = {}, {}
    for ranking in rankings:
        for position, hit in enumerate(ranking, 1):
            scores[hit.id] = scores.get(hit.id, 0) + 1 / (k + position)
            hits[hit.id] = hit
    best = sorted(scores, key=lambda id_: (-scores[id_], id_))[:limit]
    return [Hit(id_, hits[id_].content, scores[id_]) for id_ in best]


def hybrid_search(connection, question, vector, limit, candidates=10):
    lists = [search(connection, question, vector, candidates) for search in (vector_search, keyword_search)]
    return merge(lists, limit)


METHODS = {"vector": vector_search, "keyword": keyword_search, "hybrid": hybrid_search}


def main():
    from embeddings import embed_question

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("question")
    parser.add_argument("--method", choices=METHODS, default="vector")
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()
    with connect() as connection:
        for hit in METHODS[args.method](connection, args.question, embed_question(args.question), args.limit):
            print(f"{hit.score:.3f}  {hit.id}\n       {' '.join(hit.content.split())[:110]}")


if __name__ == "__main__":
    main()
