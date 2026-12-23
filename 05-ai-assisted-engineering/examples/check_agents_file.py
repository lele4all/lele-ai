"""Find what is no longer true in an AGENTS.md: paths that do not exist, and lines that give no information.

    python check_agents_file.py agents-file/before.md agents-file/shop
"""

import re
import sys
from pathlib import Path

# A path has a folder or a file extension, and no spaces or placeholders.
PATH = re.compile(r"^(\./)?[\w.-]+(/[\w.-]+)+/?$|^[\w-]+\.(py|md|sh|sql|toml|ya?ml|json|txt)$")
# A new colleague cannot do anything different after reading these.
EMPTY = ("best practice", "clean code", "good test", "meaningful name", "never introduce bug", "world-class", "production-ready", "is secure")


def paths_in(text):
    """The paths in code marks and in links. A command is checked word by word."""
    marked = re.findall(r"`([^`\n]+)`", text) + [f"{link}" for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)#]+)", text)]
    return sorted({word for part in marked for word in part.split() if PATH.match(word)})


def check(text, root):
    problems = [f"does not exist: {path}" for path in paths_in(text) if not (root / path).exists()]
    for number, line in enumerate(text.splitlines(), 1):
        if any(words in line.lower() for words in EMPTY):
            problems.append(f"says nothing that can be checked, line {number}: {line.strip()[:80]}")
    return problems


def main():
    if len(sys.argv) != 3:
        sys.exit("Usage: python check_agents_file.py AGENTS.md project-folder")
    text = Path(sys.argv[1]).read_text()
    problems = check(text, Path(sys.argv[2]))
    print("\n".join(problems))
    print(f"{len(text.split())} words, {len(problems)} problems")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
