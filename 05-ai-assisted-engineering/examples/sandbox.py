"""Run code that nobody has read: in a container without network, without your files, and with limits."""

import json
import subprocess
import uuid
from pathlib import Path

IMAGE = "python:3.15-slim@sha256:0f67aa500f18586fe4e9bb124c4431661e28e5254fddab76027fc8b8fc751b8a"
HERE = Path(__file__).resolve().parent


def run(code, script="acceptance.py", seconds=20):
    """Send the code to a script inside the container, and return its output. Only this one script is visible there."""
    name = f"lele-sandbox-{uuid.uuid4().hex[:8]}"
    command = [
        *("docker", "run", "--rm", "-i", "--name", name, "--network", "none", "--read-only", "--cap-drop", "ALL"),
        *("--security-opt", "no-new-privileges", "--user", "10001", "--memory", "128m", "--pids-limit", "32", "--cpus", "1"),
        *("-v", f"{HERE / script}:/check.py:ro", IMAGE, "python", "-B", "/check.py"),
    ]
    try:
        return subprocess.run(command, input=code, capture_output=True, text=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "kill", name], capture_output=True)
        return None


def problems(code, names):
    """Run the acceptance criteria. Whatever goes wrong inside the container counts as a failure of every check."""
    done = run(code)
    if done is None:
        return dict.fromkeys(names, "it did not finish in time")
    if done.returncode == 125:
        raise SystemExit(f"Docker could not start the container: {done.stderr.strip()}")
    try:
        found = json.loads(done.stdout.splitlines()[-1])
        return {name: found[name] for name in names}
    except (json.JSONDecodeError, IndexError, KeyError, TypeError):
        return dict.fromkeys(names, "it broke the check")
