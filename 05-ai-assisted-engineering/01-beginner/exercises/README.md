# Exercises — 01 Beginner

Try each one before you open the solution. The commands run in `05-ai-assisted-engineering/examples`.

## Exercise 1 — Write the file for another folder

Write an `AGENTS.md` for the folder `coupons/`, which has [one module and two files with tests](../../examples/coupons).

- At most 100 words, and `check_agents_file.py` finds 0 problems.
- Every command works when you copy it.
- It prevents one mistake that an agent would probably make there. Read the first lines of `weak_tests.py`.

<details>
<summary>Solution</summary>

[One possible file](coupons-agents-file/AGENTS.md):

```markdown
# AGENTS.md

`coupons.py` is the example. `weak_tests.py` is bad on purpose, for a lesson: do not improve it.

## Commands

- Test, in this folder: `python -m unittest weak_tests strong_tests`
- After a change of `coupons.py`: `python ../mutate.py coupons.py strong_tests.py`

## Rules

- The lessons show the output of these commands. If a change makes it different, update the lessons too.
- Money is `Decimal`, never `float`.
```

```bash
python check_agents_file.py ../01-beginner/exercises/coupons-agents-file/AGENTS.md coupons
```

```text
67 words, 0 problems
```

An agent that sees weak tests wants to improve them. Here they are weak for a reason that the code does not show, so it is the most useful line of the
file. Try to delete each line of your version. If nothing would go wrong, leave it out.

</details>

## Exercise 2 — Turn a wish into a task

The product manager writes: *"Customers should be able to cancel an order themselves."*

1. Write at least five decisions that this sentence leaves open.
2. Write the task: goal, rules, boundaries, and acceptance criteria. Choose the answers yourself, and mark what the product manager must confirm.

<details>
<summary>Solution</summary>

**1.** Until which status? Only the owner of the order? Is the money returned, and by whom? Does the stock go back? What happens with a coupon that
was used? What if the order is shipped in the same second? Does somebody get an email?

**2.** For example:

```markdown
Goal: customers cancel an order without writing to the support.

Rules
- Only the customer of the order can cancel it. For everybody else it does not exist (404, not 403).
- Only the status "waiting for payment". (To confirm: also "paid"?)
- Cancelling twice gives the same result as once.
- The order stays in the database with the status "cancelled".

Boundaries
- No refunds and no emails in this task.
- Do not change the existing endpoints. No new dependency.

Done when
- Tests exist for: the owner, another customer, each other status, and two cancellations at the same time.
- All existing tests pass, and none of them was changed.
- The description of the pull request lists every decision that is not in this task.

Look at: how `POST /orders/{id}/pay` checks the owner.
```

The last criterion is the cheap one that people forget. The agent will find a question that you did not see. You want to read it, not to discover it.

</details>

## Exercise 3 — Do examples help?

`tasks/rules-and-examples.txt` is the same task with a table of five examples in place of the one. Examples usually help. Write down what you expect, then measure:

```bash
python compare_tasks.py --only rules-and-examples
```

Can you say now that examples are better, or worse, for this model?

<details>
<summary>Solution</summary>

In our run they did not help:

```text
rules-and-examples: 0 of 3 attempts pass every check
  attempt 1: 3 of 7 checks
    a valid coupon: expected Decimal('45.00'), got Decimal('-4.50')
    valid on the last day: expected Decimal('45.00'), got ValueError('Coupon has expired (valid until 2027-01-31)')
  attempt 2: 1 of 7 checks
    a valid coupon: expected Decimal('45.00'), got TypeError('unsupported type for timedelta days component: datetime.date')
    valid on the last day: expected Decimal('45.00'), got TypeError('unsupported type for timedelta days component: datetime.date')
  attempt 3: 5 of 7 checks
    valid on the last day: expected Decimal('45.00'), got Decimal('50.00')
    refused after the last day: expected a ValueError, got Decimal('50.00')
```

That is 3, 1, and 5 checks, against 6, 3, and 3 without the table. You **cannot** say that examples are worse. With three attempts, these numbers can change
places by chance, as in [`02-evaluation`](../../../02-evaluation/01-beginner/README.md). You can say that this advice, which is good in general, did not
repair this model, and that the criteria found it in one minute.

Your numbers will be different.

</details>
