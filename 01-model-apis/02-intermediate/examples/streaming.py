"""Show the answer while the model writes it, and compare the time to the first word with the total time."""

import time

from connection import MODEL, OPTIONS, client

start = time.monotonic()
first_text = None
finish_reason = usage = None

stream = client.chat.completions.create(
    model=MODEL,
    messages=[{"role": "user", "content": "Write a welcome text for a sticker shop, in about 80 words."}],
    max_completion_tokens=200,
    stream=True,
    stream_options={"include_usage": True},
    **OPTIONS,
)
for chunk in stream:
    if chunk.usage:
        usage = chunk.usage  # The last chunk has the token counts and no choices.
    if not chunk.choices:
        continue
    choice = chunk.choices[0]
    if choice.delta.content:
        first_text = first_text or time.monotonic() - start
        print(choice.delta.content, end="", flush=True)
    finish_reason = choice.finish_reason or finish_reason

print(f"\n\nfirst text after {first_text:.1f} s, complete after {time.monotonic() - start:.1f} s")
print("finish_reason:", finish_reason, "| output tokens:", usage.completion_tokens if usage else "unknown")
