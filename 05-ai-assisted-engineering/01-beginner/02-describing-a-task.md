# Describing a task an agent can finish

"Add coupons to the checkout." A colleague would ask you five questions. An agent usually does not ask. It chooses an answer for each one, writes
code that looks finished, and does not always tell you what it chose.

## Learning objectives

- Find the decisions that a short request leaves open.
- Write a task with a goal, rules, and acceptance criteria.
- Measure if the result is right, and not only if it looks right.

## Explanation

A task that can be finished has five parts:

| Part | It answers |
| --- | --- |
| **Goal** | Why do we need it? With the reason, small decisions go in the right direction |
| **Rules** | What must be true? Above all at the limits: the last day, the exact minimum, nothing at all |
| **Boundaries** | What must not change? Which files, interfaces, and dependencies? |
| **Acceptance criteria** | How do we both see that it is done? The best ones are commands |
| **Where to look** | An example in the project that already does something similar |

You do not have to say **how**, unless the way matters. If you write each step, you did the work already.

Some rules of thumb:

- **One task, one review.** If the change will be too big to read carefully, split it.
- **Write the acceptance criteria before the code.** After it, you will write what the code does.
- **Ask for a plan first when the task is big.** Correcting ten lines of a plan is cheaper than reviewing 600 lines of code.
- **Ask for the open questions.** "List what is not clear before you start" costs one sentence.
- **After two failed corrections, start again.** Improve the task, and use a new session. The old one is full of wrong attempts.

## Example

The same model writes the same function from two descriptions. [`vague.txt`](../examples/tasks/vague.txt):

```text
Write a Python function for discount coupons in our shop. Call it apply_coupon(total, coupon, today).
```

[`rules.txt`](../examples/tasks/rules.txt) has a goal, the types, and the rules:

```text
Write the Python function apply_coupon(total, coupon, today).

Goal: the checkout of the shop shows the total after a coupon.

Inputs:
- total: a Decimal, 0 or more, in EUR
- coupon: None, or a dict {"percent": int, "minimum": Decimal, "last_day": date}
- today: a date

Rules:
- Without a coupon, return the total unchanged.
- The coupon is valid on its last day, and not after it.
- The total must be equal to or larger than the minimum.
- If the coupon is not valid for this order, raise ValueError with a short reason.
- Round the result to 2 decimals with ROUND_HALF_UP. Never use float.

Example: total Decimal("50.00"), 10 percent, minimum Decimal("20.00") gives Decimal("45.00").

Do not print, do not read files, and use only the standard library.
```

The acceptance criteria are code, in [`acceptance.py`](../examples/acceptance.py): seven calls with the expected result. Nobody has read what the
model writes, so [`compare_tasks.py`](../examples/compare_tasks.py) runs it in the container of the last lesson.

```bash
cd 05-ai-assisted-engineering/examples
python compare_tasks.py
```

```text
vague: 0 of 3 attempts pass every check
  attempt 1: 0 of 7 checks
    a valid coupon: expected Decimal('45.00'), got AttributeError("'dict' object has no attribute 'lower'")
    no coupon: expected Decimal('50.00'), got AttributeError("'NoneType' object has no attribute 'lower'")
  attempt 2: 0 of 7 checks
    a valid coupon: expected Decimal('45.00'), got 0
    no coupon: expected Decimal('50.00'), got 0
  attempt 3: 0 of 7 checks
    a valid coupon: expected Decimal('45.00'), got Decimal('50.00')
    no coupon: expected Decimal('50.00'), got ValueError('Coupon must be a dict or a string representing the date.')

rules: 0 of 3 attempts pass every check
  attempt 1: 6 of 7 checks
    refused after the last day: expected a ValueError, got Decimal('45.00')
  attempt 2: 3 of 7 checks
    a valid coupon: expected Decimal('45.00'), got ValueError('Coupon is no longer valid on its last day.')
    refused after the last day: expected a ValueError, got Decimal('45.00')
  attempt 3: 3 of 7 checks
    a valid coupon: expected Decimal('45.00'), got ValueError('The coupon is not valid for this order.')
    refused after the last day: expected a ValueError, got Decimal('45.00')
```

Look at the vague task first. The model did not know that a coupon is a dictionary, so it guessed, and another guess each time. The code was not
"bad". It solved another problem.

With the rules, the best attempt passes 6 of 7. **No attempt passes all of them.** That is the more important result:

- A clear task gives the model what it cannot guess. It does not make a model able to write the code.
- "The coupon is valid on its last day, and not after it" was in the task, and all three attempts still accept an expired coupon.
- You only know this because of the criteria. The code of attempt 1 looks right. You will review it in level 02.

Three attempts of a model with 2 billion parameters show the difference between 0 and 3 to 6, and not much more. Real coding agents use much larger
models, and they run the tests and try again. Expect fewer mistakes from them, not none. This lesson did not measure them.

## Common mistakes

- **Describing the solution and not the problem.** "Add an `if` in line 40" gives you that line, also when the bug is somewhere else.
- **"Make it robust", "handle errors".** Say which error, and what must happen.
- **A criterion that only the author can check.** "It works well" is not one. "`python acceptance.py` shows no problem" is.
- **Leaving out what must not change.** Agents like to improve things on the way.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--turn-a-wish-into-a-task) and [exercise 3](exercises/README.md#exercise-3--do-examples-help).

## Further reading

- [GitHub: best practices for tasks of the Copilot agent](https://docs.github.com/en/copilot/tutorials/cloud-agent/get-the-best-results)
- [Claude Code: best practices](https://code.claude.com/docs/en/best-practices)
- [Python: `unittest`](https://docs.python.org/3/library/unittest.html), for acceptance criteria that run
