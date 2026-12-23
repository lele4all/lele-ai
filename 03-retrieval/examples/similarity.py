"""Compare one question with a few sentences, by meaning."""

import math

from embeddings import embed, embed_question

QUESTION = "When do I get my cash back?"
SENTENCES = [
    "The shop refunds the money within 7 business days after the item reaches the warehouse.",
    "The shop accepts credit cards and bank transfers. It does not accept cash or checks.",
    "Customers can return an item within 30 days of delivery.",
    "A steel bottle of 750 ml that keeps drinks cold for 24 hours.",
]


def cosine(a, b):
    """1 means the same direction, 0 means unrelated."""
    dot = sum(x * y for x, y in zip(a, b, strict=True))
    return dot / (math.hypot(*a) * math.hypot(*b))


if __name__ == "__main__":
    question = embed_question(QUESTION)
    print(f"{len(question)} numbers, starting with {[round(x, 3) for x in question[:4]]}")
    print(QUESTION)
    for sentence, vector in zip(SENTENCES, embed(SENTENCES), strict=True):
        print(f"  {cosine(question, vector):.2f}  {sentence}")
