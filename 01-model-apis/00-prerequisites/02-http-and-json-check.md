# HTTP and JSON check

A model API is an ordinary HTTP API: you send JSON and get JSON back. If you can explain every line on this page, you are
ready for the next level.

## Learning objectives

- Name the parts of an HTTP request and response.
- Read one field from a JSON body.
- Tell from the status code whether you or the server must fix a problem.

## Explanation

| Part | In a request | In a response |
| --- | --- | --- |
| First line | Method and path: `POST /v1/chat/completions` | Status: `200 OK` |
| Headers | `Content-Type`, `Authorization` | `Content-Type`, and sometimes `Retry-After` |
| Body | JSON with the model name and the messages | JSON with the answer, or with an error |

| Status | Meaning | Who fixes it |
| --- | --- | --- |
| `200` | It worked | Nobody |
| `400` | The request is not valid | You: correct the request |
| `401` | The key is missing or wrong | You: check the profile |
| `404` | The model or the path does not exist | You: check the name |
| `429` | Too many requests, or no credit left | Wait and try again, or check your account |
| `500`–`599` | The server failed | The server: try again later |

Remember the difference between the `4xx` you must correct and the errors you can retry. The
[retries lesson](../02-intermediate/03-streaming-timeouts-retries.md) builds on it.

## Example

The script is [`examples/http-and-json.sh`](examples/http-and-json.sh). It generates no text, so every answer is immediate:

```bash
01-model-apis/00-prerequisites/examples/http-and-json.sh
```

First, the whole exchange. Lines with `>` were sent, and lines with `<` were received:

```text
--- the full exchange
> GET /v1/models/qwen3.5:2b-q4_K_M HTTP/1.1
> Host: 127.0.0.1:11434
> User-Agent: curl/8.5.0
> Accept: */*
> 
< HTTP/1.1 200 OK
< Content-Type: application/json
< Date: Wed, 23 Dec 2026 13:14:16 GMT
< Content-Length: 86
< 
{"id":"qwen3.5:2b-q4_K_M","object":"model","created":1797972676,"owned_by":"library"}
```

Python can read one field of the body, so you do not need another tool:

```bash
curl --silent "$LLM_BASE_URL/models/$LLM_MODEL" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])'
```

```text
qwen3.5:2b-q4_K_M
```

Then two mistakes. Both answers are JSON too, with a message that says what is wrong:

```text
--- a model that does not exist
{"error":{"message":"model 'no-such-model:latest' not found","type":"not_found_error","param":null,"code":null}}

status: 404
--- a body that is not valid JSON
{"error":{"message":"unexpected EOF","type":"invalid_request_error","param":null,"code":null}}
status: 400
```

`curl` prints the body but **exits with success** on a `404`. Scripts need `--fail` or `--fail-with-body` to notice the error.

## Common mistakes

- **Pasting JSON in double quotes.** The shell changes `$` and `"` inside them. Use single quotes, or a here document.
- **Printing the `Authorization` header.** `curl --verbose` shows it. With a real key, never paste that output anywhere.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--http-and-json).

## Further reading

- [HTTP overview (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview)
- [HTTP status codes (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)
