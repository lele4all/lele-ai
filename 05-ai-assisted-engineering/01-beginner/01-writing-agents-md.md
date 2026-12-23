# Writing `AGENTS.md`

`AGENTS.md` is a README for coding agents. Many projects have one, and many of them are long, old, and full of sentences that nobody can follow. A wrong
line is worse than no line, because the agent believes it.

## Learning objectives

- Decide what belongs in `AGENTS.md`, and what does not.
- Find the lines that are not true any more with a script.
- Say what the file can and cannot do.

## Explanation

[`AGENTS.md`](https://agents.md/) is plain Markdown with no required fields, in the root of the repository. A subfolder can have its own, and the one
closest to the changed file wins. What you write in the chat wins over both. Many agents read this file. Some read another name, so check the
documentation, and let that file point to this one. Two copies will soon be different.

### What belongs in it

Ask for each line: **would a good new colleague do something wrong without it?**

| Write | Leave out |
| --- | --- |
| The exact command for the tests | "Write good tests" |
| Rules that the code does not show, with the reason | A description of the folders. The agent can list them |
| What needs a question first, and what is never allowed | "Never introduce bugs" |
| Where it is easy to be wrong: money, dates, public interfaces | What the README already says. Link it |

If a tool can check a rule, let the tool do it. A formatter in CI works every time. A sentence works most of the time.

### Does it help?

Two studies from 2026 give different answers, because they measured different things:

| Study | Result |
| --- | --- |
| [Evaluating AGENTS.md](https://arxiv.org/abs/2602.11988) | The files did not generally improve how many tasks were solved, and cost over 20% more on average. The agents did follow the instructions. Descriptions of the repository did not help. Rules that are unusual for a project did |
| [On the impact of AGENTS.md files](https://arxiv.org/abs/2601.20404) | With one agent on 124 pull requests, the median time was 29% lower, with 17% fewer output tokens. The quality was checked by hand for only 50 tasks |

So do not expect a file to make an agent clever. Expect it to save the search for a command and to prevent the mistakes that you already know. Keep it short,
because the agent reads it, and you pay for it, in every session.

It is also only text. The agent can forget it or ignore it. A rule that must never break needs a permission, a protected branch, or a check in CI.

## Example

[`before.md`](../examples/agents-file/before.md) is a typical file. It was written for this lesson. The project is a small
[coupon service](../examples/agents-file/shop). [`check_agents_file.py`](../examples/check_agents_file.py) looks for two things: paths that do not exist,
and sentences that say nothing:

```bash
cd 05-ai-assisted-engineering/examples
python check_agents_file.py agents-file/before.md agents-file/shop
```

```text
does not exist: ./run_tests.sh
does not exist: app/coupons.py
does not exist: app/database.py
does not exist: docs/architecture.md
does not exist: tests/unit/test_coupons.py
says nothing that can be checked, line 3: You are a world-class senior engineer with 20 years of experience. Always write 
says nothing that can be checked, line 19: - Follow best practices.
says nothing that can be checked, line 20: - Write good tests.
says nothing that can be checked, line 21: - Use meaningful names.
says nothing that can be checked, line 22: - Never introduce bugs.
says nothing that can be checked, line 23: - Make sure that the code is secure.
128 words, 11 problems
```

Five paths come from an older version of the project. An agent that reads this file first tries `./run_tests.sh`, which does not exist, and then has to
find out what is true.

The [new version](../examples/agents-file/shop/AGENTS.md) has the same number of words:

```markdown
# AGENTS.md

Coupon rules for the checkout. Plain Python, no dependencies.

## Commands

- Test: `python -m unittest discover tests`. Run it before you say that you are done, and paste the last lines.

## Rules

- Money is `Decimal`, never `float`. Round only in `coupons.py`, with `ROUND_HALF_UP`.
- A refused coupon raises `ValueError`. The checkout shows its text to the customer, so it has no internal details.
- Test both sides of every limit: the last day and the next one, the minimum and one cent less.
- Ask before you add a dependency, or change the arguments of `apply_coupon`. Two other services call it.

## Never

- Change or remove an existing test to make it pass. If a test is wrong, say why and stop.
```

```bash
python check_agents_file.py agents-file/shop/AGENTS.md agents-file/shop
```

```text
128 words, 0 problems
```

Every line changes what a reader does. The rule about `apply_coupon` has a reason, so the agent can also decide in a case that you did not write down.

"0 problems" does not mean that the file is good. The script cannot know that a rule is missing, or that a command that exists fails. Run the commands too:

```bash
cd agents-file/shop
python -m unittest discover tests
```

```text
.....
----------------------------------------------------------------------
Ran 5 tests in 0.000s

OK
```

This repository checks its own [`AGENTS.md`](../../AGENTS.md) with the same script in every pull request.

## Common mistakes

- **Letting the agent write the file, and keeping everything.** It describes what the agent could already see. Delete those lines.
- **A role: "You are a world-class engineer".** It gives no information about your project.
- **Adding a line after every mistake, and never removing one.** Look at the file when you change the build, as with any documentation.
- **Secrets, or internal addresses, in a public file.**
- **Trusting it as protection.** "Never touch production" is a wish. No credentials for production is a control.

## Exercise

Do [exercise 1](exercises/README.md#exercise-1--write-the-file-for-another-folder).

## Further reading

- [AGENTS.md](https://agents.md/)
- [Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?](https://arxiv.org/abs/2602.11988)
- [On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents](https://arxiv.org/abs/2601.20404)
