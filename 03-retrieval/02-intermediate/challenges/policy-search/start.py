"""The search the shop has today: it only compares words. Copy this file and improve the function."""

from search import keyword_search


def search(connection, question, limit):
    """Return the ids of the best chunks, best first."""
    return [hit.id for hit in keyword_search(connection, question, None, limit)]
