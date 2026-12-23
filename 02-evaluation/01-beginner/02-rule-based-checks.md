# Checks with rules

The dataset says what a good answer has. Now a program must decide if an answer has it. Start with plain rules: they are free, fast, and
give the same grade every time.

## Learning objectives

- Choose between an exact, a partial, and a structural check.
- Find answers that a rule grades wrongly, and decide what to do about them.

## Explanation

| Check | Question | Good for | In the example |
| --- | --- | --- | --- |
| Exact | Is the output equal to this? | Categories, codes, numbers from a schema | A label in the [challenge](../02-intermediate/challenges/ticket-prompts/README.md) |
| Partial | Does the text contain this? | Facts inside a sentence | `contains`: the answer has `9.90` |
| Structural | Does it have the right form? | Format, length, first word, valid JSON | `starts_with`, `refuses`, and at most 40 words |

[`checks.py`](../examples/checks.py) has one small function for each rule, and `grade` returns **a list of problems**. An empty list is a
correct answer. A list helps more than `False`: you see why an answer failed.

### A rule is code, and code has bugs

The first version of `contains` searched for the text `50` as a separate number. The question was "From which order value is standard
shipping free?", and the result was:

```text
fact-06 failed 3 of 3: does not contain ['50']
    Standard shipping at 4.90 is free for any order value of 50.00 or more.
```

The answer is right and the rule was wrong. Now the rule compares numbers as numbers, so `50` matches `50.00`, but not `150`:

```python
def numbers(text):
    return {Decimal(number) for number in re.findall(r"\d+(?:\.\d+)?", text)}
```

The evaluation saves every answer, so the correction needed no new calls to the model: `run_eval.py --regrade` applies the new rules to
the saved answers. The score of `v1` went from 39% to 43%, and **the assistant had not changed**. So:

- When a case fails, read the answer before you change the prompt.
- After you change a rule, grade the old results again. Two scores are comparable only with the same rules.

## Example

These rules are plain functions, so you can try them without a model:

```bash
cd 02-evaluation/examples
python - <<'PY'
from checks import grade

print(grade({"check": {"contains": ["9.90"]}}, "Express shipping always costs 9.90."))
print(grade({"check": {"starts_with": "no"}}, "For your order of 60.00, express shipping costs 9.90 and is not free."))
print(grade({"check": {"starts_with": "no"}}, "No, the shop ships free shipping for orders of 50.00 or more with Express shipping."))
PY
```

```text
[]
["does not start with 'no'"]
[]
```

The second and the third answers are shortened or complete answers of the model, and both grades deserve a discussion:

| Answer | Grade | Is the grade right? |
| --- | --- | --- |
| "For your order of 60.00, express shipping costs 9.90 and is not free." | Wrong | The content is right, but the answer does not start with "No". It is a mistake only if the format matters to you |
| "No, the shop ships free shipping for orders of 50.00 or more with Express shipping (...)" | Correct | The first word is right and the reason is **wrong**. The rule cannot see it |

The first is a **false alarm**, and the second is a **miss**. Every automatic check has both. Read some correct answers too, not only the
ones that fail, because a miss never shows up in the list of failures.

A stricter rule usually has fewer misses and more false alarms. Choose by what a mistake costs: a false alarm costs you a minute, and a
miss can reach a customer.

## Common mistakes

- **Comparing a whole sentence.** The model never writes it the same way twice.
- **Searching for text when you mean a number.** `9.90` is also inside `19.90`.
- **Trusting the grade without reading any answer.**
- **Making the rules easier until the score looks good.** Change a rule because it is wrong, not because it fails.

## Exercise

Do [exercise 2](exercises/README.md#exercise-2--checks-with-rules).

## Further reading

- [Python: regular expressions](https://docs.python.org/3/library/re.html)
