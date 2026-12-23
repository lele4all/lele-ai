"""A helper that lets the model propose a cancellation, and lets only the customer cancel."""

import itertools

from agent import Arguments, Tool, ToolError
from pydantic import Field

SECONDS_TO_CONFIRM = 10 * 60


class CancelArguments(Arguments):
    order_id: int = Field(description="The number of the order that this customer wants to cancel, such as 1042")


class OrderHelper:
    """One conversation with one customer, who is already logged in."""

    def __init__(self, customer, orders, clock):
        self.customer, self.orders, self.clock = customer, orders, clock
        self.waiting, self.ids = {}, itertools.count(1)

    def problem(self, order_id):
        """Why this customer cannot cancel this order now, or None."""
        order = self.orders.get(order_id)
        if order is None or order["customer"] != self.customer:
            return f"This customer has no order {order_id}."
        if order["status"] != "waiting for payment":
            return f"Order {order_id} cannot be cancelled, because its status is: {order['status']}."
        return None

    def tools(self):
        def request(arguments):
            if problem := self.problem(arguments.order_id):
                raise ToolError(problem)
            if arguments.order_id not in [order_id for order_id, _ in self.waiting.values()]:
                self.waiting[next(self.ids)] = (arguments.order_id, self.clock())
            return {"status": "Not cancelled yet. The customer must press the button to confirm."}

        return [Tool("request_cancellation", "Prepare the cancellation of one order.", CancelArguments, request)]

    def drafts(self):
        return [
            {"id": id_, "order_id": order_id, "product": self.orders[order_id]["product"]}
            for id_, (order_id, _) in self.waiting.items()
        ]

    def confirm(self, draft_id):
        order_id, created = self.waiting.pop(draft_id, (None, 0))
        # Check again: the order can change while the customer reads.
        if order_id is None or self.clock() - created > SECONDS_TO_CONFIRM or self.problem(order_id):
            return False
        self.orders[order_id]["status"] = "cancelled"
        return True
