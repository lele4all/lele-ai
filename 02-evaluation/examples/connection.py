"""The connection every example shares. It reads the profile, so no address, key, or model name is in the code."""

import os

from openai import OpenAI

try:
    client = OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], timeout=120)
    MODEL = os.environ["LLM_MODEL"]
except KeyError as missing:
    raise SystemExit(f"{missing} is not set. Run: source models/ollama.sh") from None

# Some providers refuse the reasoning_effort field, so it is sent only when the profile sets it.
effort = os.environ.get("LLM_REASONING_EFFORT")
OPTIONS = {"reasoning_effort": effort} if effort else {}
