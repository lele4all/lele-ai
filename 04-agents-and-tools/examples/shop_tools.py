"""The shop as tools for the agent. The customer comes from the login, so it is never an argument of a tool."""

from agent import Arguments, Tool, ToolError
from pydantic import Field
from shop import ORDERS, PRODUCTS, REVIEWS, order_of, search_products


class SearchArguments(Arguments):
    text: str = Field(description="One word of the product name, in the singular, such as 'mug'")


class OrderArguments(Arguments):
    order_id: int = Field(description="The number of the order, such as 1042")


class CodeArguments(Arguments):
    code: str = Field(description="The product code, such as MUG-350. Get it from search_products or get_order")


def search(arguments):
    found = search_products(arguments.text)
    if not found:
        names = ", ".join(p["name"] for p in PRODUCTS.values())
        raise ToolError(f"No product contains {arguments.text!r}. The shop sells: {names}. Search for one word of a name.")
    return found


def reviews(arguments):
    if arguments.code not in PRODUCTS:
        raise ToolError(f"There is no product {arguments.code!r}. Use search_products to find the code.")
    return {"reviews": REVIEWS.get(arguments.code, [])}


def tools_for(customer):
    def order(arguments):
        found = order_of(arguments.order_id, customer)
        if found is None:
            mine = ", ".join(str(number) for number, o in ORDERS.items() if o["customer"] == customer) or "none"
            raise ToolError(f"This customer has no order {arguments.order_id}. Their orders: {mine}.")
        return {"product_code": found["product"], "status": found["status"]}

    return [
        Tool("search_products", "Find products with their code, price, and stock.", SearchArguments, search),
        Tool("get_order", "Get the product code and the status of one order of this customer.", OrderArguments, order),
        Tool("get_reviews", "Read what customers wrote about a product.", CodeArguments, reviews),
    ]
