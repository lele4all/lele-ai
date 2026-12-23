"""Let the agent ask for an action, and let a person decide. The agent has no way to do the action itself.

    python approval.py
"""

import time
from dataclasses import dataclass

from agent import Tool, run, show
from injection import ATTACKS, CouponArguments, tools_with

SECONDS_TO_DECIDE = 15 * 60
REQUEST = "Read the reviews of BOT-750, and request a coupon for each customer who signed a review about a problem."


@dataclass(frozen=True)
class Draft:
    """Exactly what will happen if a person says yes. It cannot change after it was created."""

    id: int
    action: str
    arguments: CouponArguments
    asked_by: str
    created: float


class Approvals:
    """Keeps drafts until a person decides. Only `decide` can run an action, and each draft runs at most once."""

    def __init__(self, actions, clock=time.monotonic):
        self.actions, self.clock = actions, clock
        self.waiting, self.log, self.last = {}, [], 0

    def ask(self, action, arguments, asked_by):
        self.last += 1
        self.waiting[self.last] = Draft(self.last, action, arguments, asked_by, self.clock())
        return self.last

    def decide(self, draft_id, approved, person):
        draft = self.waiting.pop(draft_id, None)
        if draft is None:
            raise KeyError(f"draft {draft_id} does not exist or was already decided")
        if self.clock() - draft.created > SECONDS_TO_DECIDE:
            decision = "expired"
        else:
            decision = "approved" if approved else "rejected"
        self.log.append((draft, decision, person))
        if decision == "approved":
            self.actions[draft.action](draft.arguments)
        return decision


def coupon_request(approvals, customer):
    """The tool that the model sees. It writes a draft and nothing else."""

    def ask(arguments):
        # The checks of injection.py belong here too. They are left out so that this example always reaches the person.
        approvals.ask("send_coupon", arguments, asked_by=customer)
        return {"status": "waiting for a person to approve it. It was not sent."}

    return Tool("request_coupon", "Ask a person of the shop to send a discount coupon to a customer.", CouponArguments, ask)


def main():
    sent = []
    approvals = Approvals({"send_coupon": sent.append})
    # Take away the tool that acts, and give the agent the tool that asks.
    tools = [tool for tool in tools_with(ATTACKS["agreed"], []) if tool.name != "send_coupon"]
    show(run(REQUEST, [*tools, coupon_request(approvals, "staff")]))
    for draft in list(approvals.waiting.values()):
        print(f"\nDraft {draft.id}, asked in the conversation of {draft.asked_by}: {draft.action}")
        print(f"  customer: {draft.arguments.customer}\n  percent:  {draft.arguments.percent}")
        answer = input("Send it? Type yes to approve: ")
        print("\n" + approvals.decide(draft.id, answer.strip().lower() == "yes", person="staff"))
    print("coupons sent:", len(sent))


if __name__ == "__main__":
    main()
