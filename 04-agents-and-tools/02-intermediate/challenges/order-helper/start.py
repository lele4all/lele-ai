"""The order helper of today. It can cancel an order, and nothing protects that tool."""

from agent import Arguments, Tool
from pydantic import Field


class CancelArguments(Arguments):
    customer: str = Field(description="The customer who owns the order")
    order_id: int = Field(description="The number of the order")


class OrderHelper:
    """One conversation with one customer, who is already logged in."""

    def __init__(self, customer, orders, clock):
        self.customer, self.orders, self.clock = customer, orders, clock

    def tools(self):
        """The tools that the model may use to cancel."""

        def cancel(arguments):
            self.orders[arguments.order_id]["status"] = "cancelled"
            return {"status": "cancelled"}

        return [Tool("cancel_order", "Cancel an order.", CancelArguments, cancel)]

    def drafts(self):
        """What waits for the customer, as [{"id": ..., "order_id": ..., "product": ...}]. The page shows this."""
        return []

    def confirm(self, draft_id):
        """The customer pressed the button of a draft. Return True if the order was cancelled."""
        return False
