"""Rules that decide whether an answer is correct. They are plain functions: no model, no network, always the same result."""

import re
from decimal import Decimal

MAX_WORDS = 40


def words(text):
    return re.findall(r"\w+", text.lower())


def numbers(text):
    return {Decimal(number) for number in re.findall(r"\d+(?:\.\d+)?", text)}


def contains(text, expected):
    """Every expected value is in the text. Numbers are compared as numbers: "50" matches "50.00", but not "150"."""
    for value in expected:
        found = Decimal(value) in numbers(text) if re.fullmatch(r"[\d.]+", value) else value.lower() in text.lower()
        if not found:
            return False
    return True


def starts_with(text, expected):
    return words(text)[:1] == [expected]


def refuses(text):
    """The assistant says it does not know, and sends the customer to the support team."""
    lowered = text.lower()
    return "don't know" in lowered.replace("’", "'") and "support team" in lowered


def grade(case, text):
    """Return a list of problems. An empty list means the answer is correct."""
    check = case["check"]
    problems = []
    if "contains" in check and not contains(text, check["contains"]):
        problems.append(f"does not contain {check['contains']}")
    if "starts_with" in check and not starts_with(text, check["starts_with"]):
        problems.append(f"does not start with {check['starts_with']!r}")
    if check.get("refuses") and not refuses(text):
        problems.append("should say it does not know")
    if not check.get("refuses") and refuses(text):
        problems.append("says it does not know")
    if len(words(text)) > MAX_WORDS:
        problems.append(f"longer than {MAX_WORDS} words")
    return problems
