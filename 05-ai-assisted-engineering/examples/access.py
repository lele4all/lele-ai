"""What can a program see and do when you start it? A coding agent runs commands with the same rights.

    python access.py             # as you
    python access.py --sandbox   # the same script, in the container of sandbox.py

It prints names and numbers only. It never opens a file or prints a value.
"""

import os
import re
import sys
import urllib.request
from pathlib import Path

CREDENTIALS = (".ssh", ".aws", ".kube", ".netrc", ".git-credentials", ".config/gh", ".docker/config.json")
SECRET_NAME = re.compile(r"KEY|TOKEN|SECRET|PASSWORD", re.IGNORECASE)


def internet():
    try:
        with urllib.request.urlopen("https://pypi.org/simple/pip/", timeout=5):
            return True
    except OSError:
        return False


def report(home, environment, online):
    found = [name for name in CREDENTIALS if (home / name).exists()]
    try:
        files = len(list(home.iterdir()))
    except OSError:
        files = 0
    return [
        ("user", str(os.getuid())),
        ("home folder", f"{home}, {files} entries"),
        ("places with credentials", ", ".join(found) or "none"),
        ("variables with a secret name", str(sum(bool(SECRET_NAME.search(name)) for name in environment))),
        ("can write in this folder", "yes" if os.access(".", os.W_OK) else "no"),
        ("can send data to the internet", "yes" if online else "no"),
    ]


def main():
    if "--sandbox" in sys.argv:
        from sandbox import run

        done = run("", script="access.py", seconds=40)
        print("the container did not finish" if done is None else done.stdout + done.stderr, end="")
        return
    for name, value in report(Path.home(), os.environ, internet()):
        print(f"{name:<32}{value}")


if __name__ == "__main__":
    main()
