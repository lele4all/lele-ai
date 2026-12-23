"""One interface for the application, and one adapter for each way to reach a model.

LLM_ADAPTER chooses the adapter: "chat-completions" (default) or "ollama-native".
"""

import json
import os
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from openai import OpenAI


@dataclass(frozen=True)
class Reply:
    """The application's own type. No provider's type leaves this file."""

    text: str
    input_tokens: int
    output_tokens: int
    complete: bool


class ChatModel(Protocol):
    def reply(self, system: str, user: str, max_tokens: int) -> Reply: ...


class ChatCompletionsModel:
    """Any server that accepts the Chat Completions format, local or hosted."""

    def __init__(self, base_url, api_key, model, effort=""):
        self.client = OpenAI(base_url=base_url, api_key=api_key, timeout=120)
        self.model = model
        self.options = {"reasoning_effort": effort} if effort else {}

    def reply(self, system, user, max_tokens):
        reply = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            max_completion_tokens=max_tokens,
            **self.options,
        )
        choice = reply.choices[0]
        return Reply(
            text=choice.message.content or "",
            input_tokens=reply.usage.prompt_tokens,
            output_tokens=reply.usage.completion_tokens,
            complete=choice.finish_reason == "stop",
        )


class OllamaNativeModel:
    """Ollama's own API. It can set the context window for each request, which the shared format cannot."""

    def __init__(self, base_url, model, context_tokens=2048):
        self.url = base_url.removesuffix("/").removesuffix("/v1") + "/api/chat"
        self.model = model
        self.context_tokens = context_tokens

    def reply(self, system, user, max_tokens):
        body = {
            "model": self.model,
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "think": False,
            "stream": False,
            "options": {"num_predict": max_tokens, "num_ctx": self.context_tokens},
        }
        request = urllib.request.Request(
            self.url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=120) as response:
            data = json.load(response)
        return Reply(
            text=data["message"]["content"],
            input_tokens=data["prompt_eval_count"],
            output_tokens=data["eval_count"],
            complete=data["done_reason"] == "stop",
        )


def model_from_environment() -> ChatModel:
    adapter = os.environ.get("LLM_ADAPTER", "chat-completions")
    base_url, model = os.environ["LLM_BASE_URL"], os.environ["LLM_MODEL"]
    if adapter == "chat-completions":
        return ChatCompletionsModel(
            base_url, os.environ["LLM_API_KEY"], model, os.environ.get("LLM_REASONING_EFFORT", "")
        )
    if adapter == "ollama-native":
        return OllamaNativeModel(base_url, model)
    raise ValueError(f"unknown LLM_ADAPTER: {adapter}")


def describe_product(model: ChatModel, name: str) -> Reply:
    """Application code. It does not know which provider answers."""
    return model.reply("You write for the LeLe Shop. Use one short sentence.", f"Describe the product: {name}", 60)


if __name__ == "__main__":
    print(describe_product(model_from_environment(), "LeLe mug"))
