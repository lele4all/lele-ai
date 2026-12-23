# Challenge — Ticket prompts

The support team of the LeLe Shop wants to sort messages from customers into four categories: `damaged`, `delivery`, `payment`, and
`product_question`. Two colleagues wrote a prompt each. Each one says that theirs is better, and each one tried it with three messages.

**Find out which prompt is better, and show that the difference is not luck.**

## What you have

- [`tickets.jsonl`](tickets.jsonl): 40 messages, 10 of each category, with the correct label. Read them: if you disagree with a
  label, write down why before you run anything.
- [`prompt-a.txt`](prompt-a.txt) and [`prompt-b.txt`](prompt-b.txt): the two prompts. Use them as they are.

## Requirements

1. Classify every ticket with both prompts, with the model from the sourced profile. Send the prompt as the system message and the ticket
   as the user message.
2. Run each ticket at least twice with each prompt.
3. An answer that is not exactly one category is wrong. Do not repair it, but a final period or a capital letter is fine. Decide the rule
   before you see the results.
4. Report the score of each prompt, and **which categories are confused** with which.
5. Compare ticket by ticket, list the tickets that got better and worse, and say how easily luck explains the difference.
6. Write a recommendation of at most five sentences for the support team. Include one thing that your test does not show.

## Acceptance criteria

- [ ] One command produces the whole report.
- [ ] The classification code has at least one test that needs no model.
- [ ] The runs of one ticket do not count as independent tickets.
- [ ] Your recommendation names the winner, the size of the difference, the most common mistake that remains, and a limit of the test.
- [ ] You can explain the result to someone who does not know what a permutation test is.

## Hints

- [`compare.py`](../../../examples/compare.py) already compares two lists of results. Look at the fields it needs.
- `send_to_model` in [`assistant.py`](../../../examples/assistant.py) takes messages and returns text.
- Try three tickets before you run all of them. The whole comparison takes a few minutes.

## After you finish

Compare with the [reference solution](../../solutions/ticket-prompts/README.md). Then write a third prompt that fixes the most common
mistake, and prepare to explain why the same 40 tickets are no longer enough to prove that it is better.
