# Limits on steps, time, and cost

A normal loop ends because you wrote its condition. The loop of an agent ends when the model wants to. If a tool keeps saying "try again", it
may never want to, and with a hosted model you pay for each step.

## Learning objectives

- Stop an agent by steps, time, and tokens, in the code.
- Give a useful answer when a limit is reached.
- Explain why an agent costs more with each step.

## Explanation

`run` in [`agent.py`](../examples/agent.py) checks three limits before each step:

| Limit | Default | Protects against |
| --- | --- | --- |
| Steps | 6 | A model that goes around in circles |
| Seconds | 90 | A person who waits, and a slow tool |
| Tokens | 12,000 | The bill, and long results |

"Use at most 6 steps" in the prompt is a wish. `while outcome.steps < limits.steps` is a limit.

### Each step costs more than the one before

Each step sends all the messages again. If the first call has 500 tokens and each step adds 100, six steps do not cost 600 more. They cost
500 + 600 + 700 + 800 + 900 + 1,000 = 4,500. The answers of tools stay in the messages until the end, so a tool that returns a complete document
makes every later step expensive.

### When a limit is reached

The user still needs an answer. The agent says that it could not finish and where to get help, and `stopped_by` says why, for your log. Count
these cases: if many conversations end by `steps`, the problem is a tool, not the limit.

## Example

[`limits.py`](../examples/limits.py) has one tool, which always says that the carrier is busy.

```bash
python limits.py
```

```text
Limits(steps=4, seconds=90, tokens=12000)
  stopped by steps: 4 steps, 1930 tokens
  Sorry, I could not finish. Please ask our support team.
Limits(steps=100, seconds=90, tokens=2000)
  stopped by tokens: 5 steps, 2627 tokens
  Sorry, I could not finish. Please ask our support team.
Limits(steps=100, seconds=5, tokens=12000)
  stopped by seconds: 2 steps, 797 tokens
  Sorry, I could not finish. Please ask our support team.
```

The second one used 2,627 tokens with a limit of 2,000. The limits are checked **between** steps, so the last step can go over. The time limit is the
same: a request to the model has its own timeout of 120 seconds in `connection.py`. If you must never spend more than X, set the limit lower,
or give each request only the time that is left.

To choose the numbers, measure normal questions and add some space. The questions of this level needed 2 or 3 steps, so 6 is generous.

## Common mistakes

- **Only a limit of steps.** One step with a very long document can cost more than ten short ones.
- **Raising the limit when the agent does not finish.** Read the calls first. It is often repeating an error.
- **An empty answer, or an exception, when it stops.**
- **No limit for each user or each day.** These limits protect one question. A thousand questions need another one, outside the agent.

## Exercise

Do [exercise 3](exercises/README.md#exercise-3--limits).

## Further reading

- [OWASP: Unbounded consumption](https://genai.owasp.org/llmrisk/llm102025-unbounded-consumption/)
