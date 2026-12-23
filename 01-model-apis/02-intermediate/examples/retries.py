"""See which failures the client retries, and which ones it reports at once."""

import time

from flaky_server import FlakyServer
from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI


def call(title, *steps, timeout=5.0, max_retries=2):
    with FlakyServer(*steps) as server:
        client = OpenAI(base_url=server.url, api_key="fake", timeout=timeout, max_retries=max_retries)
        start = time.monotonic()
        try:
            reply = client.chat.completions.create(model="fake", messages=[{"role": "user", "content": "Hi"}])
            result = f"answer: {reply.choices[0].message.content}"
        except APITimeoutError:  # A kind of APIConnectionError, so it comes first.
            result = "APITimeoutError"
        except APIConnectionError:
            result = "APIConnectionError"
        except APIStatusError as error:
            result = f"{type(error).__name__} (status {error.status_code})"
        print(f"{title:42} | requests: {server.requests} | {time.monotonic() - start:4.1f} s | {result}")


if __name__ == "__main__":
    call("no failure", 200)
    call("one rate limit, then success", 429, 200)
    call("two server errors, then success", 500, 503, 200)
    call("the server never recovers", 500, 500, 500)
    call("a request the server refuses", 400, 200)
    call("a wrong key", 401, 200)
    call("a slow server", 3.0, 3.0, 3.0, timeout=0.5)
    call("a slow server, without retries", 3.0, timeout=0.5, max_retries=0)
