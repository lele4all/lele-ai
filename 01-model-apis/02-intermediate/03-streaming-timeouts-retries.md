# Streaming, timeouts, and retries

A model call can take seconds or minutes, and it can fail for reasons that have nothing to do with your code. A good client makes
the wait bearable, gives up in time, and repeats only what is worth repeating.

## Learning objectives

- Stream an answer, and measure the time to the first word.
- Choose a timeout and a number of retries, and calculate the worst case.
- Say which errors to retry, and when a retry is dangerous.

## Explanation

**Streaming** sends the answer in small pieces while the model writes. The total time is the same, but the reader starts at once.

A **timeout** is the longest you wait. A **retry** sends the same request again. The client used here has defaults you should know:

| Setting | Default in `openai` 3.75.0 | In these lessons |
| --- | --- | --- |
| `timeout` | 10 minutes | 120 seconds, in `connection.py` |
| `max_retries` | 2, so up to 3 requests | The default |

| Failure | Retry? | Why |
| --- | --- | --- |
| Connection error, timeout | Yes, a few times | Probably temporary |
| `429` | Yes, after the wait the server asks for | You were too early |
| `500` and above | Yes, a few times | The server's problem |
| `400`, `401`, `404` | **No** | The same request will fail again |

The client waits a little longer before each retry, with some randomness, so that a thousand clients do not all come back in the same
second. This is called **exponential backoff with jitter**.

**The worst case is longer than the timeout.** With a timeout of 30 seconds and two retries, a user can wait more than 90 seconds.

## Example

### Streaming

```bash
python 01-model-apis/02-intermediate/examples/streaming.py
```

```text
Welcome to your new favorite stop at the corner! This sticker shop offers an endless world of creativity waiting for you, (...)

first text after 0.4 s, complete after 7.4 s
finish_reason: stop | output tokens: 112
```

The reader waits 0.4 seconds instead of 7.4. In [the code](examples/streaming.py), note that the text comes in `delta.content`, that
`finish_reason` arrives near the end, and that the token counts come last, and only because the request asks for them with
`include_usage`.

A stream can also **break in the middle**, after the user has read half of the answer. The client does not retry that. And you cannot
validate JSON until it is complete, so stream text for people, not data for programs.

### Failures, on purpose

You cannot ask a real model to fail. [`flaky_server.py`](examples/flaky_server.py) is a fake server that does, on your computer and for
free. [`retries.py`](examples/retries.py) gives it a list of failures and counts the requests:

```bash
python 01-model-apis/02-intermediate/examples/retries.py
```

```text
no failure                                 | requests: 1 |  0.0 s | answer: Hello!
one rate limit, then success               | requests: 2 |  1.0 s | answer: Hello!
two server errors, then success            | requests: 3 |  1.2 s | answer: Hello!
the server never recovers                  | requests: 3 |  1.2 s | InternalServerError (status 500)
a request the server refuses               | requests: 1 |  0.0 s | BadRequestError (status 400)
a wrong key                                | requests: 1 |  0.0 s | AuthenticationError (status 401)
a slow server                              | requests: 3 |  3.0 s | APITimeoutError
a slow server, without retries             | requests: 1 |  0.5 s | APITimeoutError
```

- The second line waited one second because the server sent `Retry-After: 1`.
- The timeout in the last two lines is 0.5 seconds. With retries, the user waited **six times longer** for the same error.

### When a retry is dangerous

A timeout does not mean that nothing happened. The server may have done the work, and a hosted provider may have charged for it.
Asking for a text twice is harmless. Asking twice for something with an effect, such as sending an email from a tool, does it twice.
Do the action outside the retried call, or give it an identifier so that the second attempt is recognized. That property is called
**idempotency**.

## Common mistakes

- **Retrying everything in a loop.** You hide your own bugs, and you add load to a server in trouble.
- **Retrying in two places.** Three attempts in your code times three in the client is nine requests.
- **No plan for the final failure.** Decide what the user sees: a message, a simpler answer, or a queue for later.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--streaming-and-retries).

## Further reading

- [openai-python: retries and timeouts](https://github.com/openai/openai-python#retries)
- [Exponential backoff and jitter (AWS)](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/)
