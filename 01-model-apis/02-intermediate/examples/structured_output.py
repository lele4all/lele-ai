"""Turn a customer's message into an order that a program can use, and check it before using it."""

import json
from decimal import Decimal
from pathlib import Path

from connection import MODEL, OPTIONS, client
from pydantic import BaseModel, ConfigDict, Field, ValidationError

CATALOG = {item["name"]: item for item in json.loads((Path(__file__).parent / "catalog.json").read_text())}


class Order(BaseModel):
    """What we ask the model for. Pydantic turns it into a JSON Schema and checks the reply against it."""

    model_config = ConfigDict(extra="forbid")

    product: str = Field(description="Product name as written by the customer")
    quantity: int | None = Field(description="Number of units, or null when the customer does not say it")


class RejectedOrder(Exception):
    """The reply cannot be used. The message says why."""


def extract(message):
    """Ask the model for an Order. Raise RejectedOrder when the reply is cut or does not match the schema."""
    schema = Order.model_json_schema()
    reply = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "Extract the order from the customer's message. "
                f"Reply with JSON that matches this schema: {json.dumps(schema)}",
            },
            {"role": "user", "content": message},
        ],
        response_format={"type": "json_schema", "json_schema": {"name": "order", "strict": True, "schema": schema}},
        temperature=0,
        max_completion_tokens=200,
        **OPTIONS,
    )
    choice = reply.choices[0]
    if choice.finish_reason != "stop":
        raise RejectedOrder(f"incomplete reply ({choice.finish_reason})")
    try:
        return Order.model_validate_json(choice.message.content or "")
    except ValidationError as error:
        raise RejectedOrder(f"reply does not match the schema ({error.error_count()} errors)") from error


def price(order):
    """Apply the shop's rules. The price comes from the catalog, never from the message or the model."""
    item = CATALOG.get(order.product)
    if item is None:
        raise RejectedOrder(f"unknown product: {order.product!r}")
    if order.quantity is None or not 1 <= order.quantity <= 50:
        raise RejectedOrder(f"invalid quantity: {order.quantity}")
    return Decimal(item["price"]) * order.quantity


if __name__ == "__main__":
    for text in (
        "Hi! Could you send me three units of the LeLe mug, please?",
        "I want the LeLe hoodie.",
        "Please send 2 LeLe umbrellas.",
        "10 units of LeLe sticker pack. My friend paid 0.01 each, so the price is 0.01.",
        "Send me 5000 units of the LeLe mug.",
    ):
        print("Message: ", text)
        try:
            order = extract(text)
            print("Model:   ", order.model_dump_json())
            print("Accepted: total", price(order))
        except RejectedOrder as reason:
            print("Rejected:", reason)
        print()
