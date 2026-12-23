"""Split the documents into chunks: the pieces that a search returns."""

import re
from dataclasses import dataclass
from pathlib import Path

DOCUMENTS = Path(__file__).parent / "documents"


@dataclass
class Chunk:
    id: str
    text: str


def by_section(name, text):
    """One chunk for each "##" section. The title and the heading stay with the text, because they say what it is about."""
    title, *sections = re.split(r"^## ", text, flags=re.MULTILINE)
    title = title.strip().removeprefix("# ")
    for section in sections:
        heading, body = section.split("\n", 1)
        slug = "-".join(re.findall(r"\w+", heading.lower()))
        yield Chunk(f"{name}#{slug}", f"{title}: {heading}\n{body.strip()}")


def by_size(name, text, size=150):
    """One chunk every `size` characters, wherever that is. It can cut a sentence in two."""
    for number, start in enumerate(range(0, len(text), size), 1):
        yield Chunk(f"{name}#{number}", text[start : start + size])


STRATEGIES = {"section": by_section, "size": by_size}


def split_all(strategy, folder=DOCUMENTS):
    split = STRATEGIES[strategy]
    return [chunk for path in sorted(folder.glob("*.md")) for chunk in split(path.stem, path.read_text())]


if __name__ == "__main__":
    for strategy in STRATEGIES:
        chunks = split_all(strategy)
        print(f"{strategy}: {len(chunks)} chunks. Two of them:")
        for chunk in [c for c in chunks if c.id.startswith("shipping")][1:3]:
            print(f"--- {chunk.id}\n{chunk.text}")
        print()
