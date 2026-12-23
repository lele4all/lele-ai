"""The only file that knows the provider. The address, the key, and the models come from the profile."""

import os
from functools import lru_cache

from openai import OpenAI


@lru_cache
def client():
    return OpenAI(base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"], max_retries=1)


def chat(messages, definitions, timeout):
    """Return the message of the model as a dictionary, and the tokens it used."""
    effort = os.environ.get("LLM_REASONING_EFFORT")
    reply = client().chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=messages,
        tools=definitions,
        temperature=0,
        max_completion_tokens=300,
        timeout=timeout,
        **({"reasoning_effort": effort} if effort else {}),
    )
    return reply.choices[0].message.model_dump(exclude_none=True), reply.usage.total_tokens


def embed(texts):
    """Return one vector for each text, in the same order."""
    reply = client().embeddings.create(model=os.environ["LLM_EMBEDDING_MODEL"], input=texts, encoding_format="float", timeout=120)
    return [item.embedding for item in sorted(reply.data, key=lambda item: item.index)]
