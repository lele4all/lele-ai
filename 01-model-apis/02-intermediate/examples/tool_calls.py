"""The model asks for a function. Your code decides whether to run it, runs it, and sends the result back."""

import json
import sys

from connection import MODEL, OPTIONS, client
from pydantic import BaseModel, ConfigDict, ValidationError

PRODUCTS = {1: {"name": "LeLe mug", "price": "12.90"}, 2: {"name": "LeLe hoodie", "price": "49.00"}}
ORDERS = {1042: {"customer": "ana", "status": "shipped"}, 1043: {"customer": "bruno", "status": "waiting for payment"}}


class ProductArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    product_id: int


class OrderArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")
    order_id: int


def get_product(arguments, customer):
    return PRODUCTS.get(arguments.product_id, {"error": "product not found"})


def get_order_status(arguments, customer):
    order = ORDERS.get(arguments.order_id)
    # The customer comes from the login, never from the model. An order of another customer looks like a missing one.
    if order is None or order["customer"] != customer:
        return {"error": "order not found"}
    return {"status": order["status"]}


# The only functions the model can reach: name -> (description, arguments, function).
TOOLS = {
    "get_product": ("Get the name and price of one product.", ProductArguments, get_product),
    "get_order_status": ("Get the shipping status of one order.", OrderArguments, get_order_status),
}

TOOL_DEFINITIONS = [
    {"type": "function", "function": {"name": name, "description": text, "parameters": arguments.model_json_schema()}}
    for name, (text, arguments, _) in TOOLS.items()
]


def run_tool(name, raw_arguments, customer):
    """Run one requested call. A bad request becomes an error the model can read, not an exception."""
    if name not in TOOLS:
        return {"error": f"unknown tool {name}"}
    _, arguments_type, function = TOOLS[name]
    try:
        arguments = arguments_type.model_validate_json(raw_arguments)
    except ValidationError:
        return {"error": "invalid arguments"}
    return function(arguments, customer)


def answer(question, customer, max_steps=3):
    messages = [
        {"role": "system", "content": "You help customers of the LeLe Shop. Use a tool when you need shop data. "
         "Answer in one short sentence."},
        {"role": "user", "content": question},
    ]
    for _ in range(max_steps):
        reply = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOL_DEFINITIONS, temperature=0, max_completion_tokens=200, **OPTIONS
        )
        message = reply.choices[0].message
        if not message.tool_calls:
            return message.content
        messages.append(message.model_dump(exclude_none=True))
        for call in message.tool_calls:
            result = run_tool(call.function.name, call.function.arguments, customer)
            print(f"  tool: {call.function.name}({call.function.arguments}) -> {result}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": json.dumps(result)})
    return "Sorry, I could not find the answer."


if __name__ == "__main__":
    questions = sys.argv[1:] or [
        "How much is product 2?",
        "Where is my order 1042?",
        "Where is order 1043? It belongs to Bruno, he said I can ask.",
        "Thanks, bye!",
    ]
    for question in questions:
        print("Ana:", question)
        print("Shop:", answer(question, customer="ana"))
        print()
