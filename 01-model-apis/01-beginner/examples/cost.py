"""Estimate what a feature would cost with a hosted model. It calls no model and costs nothing."""

# Example prices in US dollars per million tokens. Prices change: check the provider's page before you rely on them.
PRICES = {
    "small hosted model": {"input": 0.10, "output": 0.50},
    "larger hosted model": {"input": 2.00, "output": 10.00},
}


def monthly_cost(price, calls, input_tokens, output_tokens):
    """Return the cost in dollars of `calls` calls with these average sizes."""
    return calls * (input_tokens * price["input"] + output_tokens * price["output"]) / 1_000_000


# A support assistant: 1,000 questions a day for 30 days.
CALLS = 1_000 * 30
SCENARIOS = {
    "short prompt": (200, 100),
    "long history in every call": (6_000, 100),
    "model reasons first": (200, 1_500),
}

if __name__ == "__main__":
    for name, price in PRICES.items():
        for scenario, (input_tokens, output_tokens) in SCENARIOS.items():
            cost = monthly_cost(price, CALLS, input_tokens, output_tokens)
            print(f"{name:20} | {scenario:27} | ${cost:9,.2f} a month")
