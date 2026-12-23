# Loyalty points

Customers earn points when they pay, and use them for a later order.

## Earning

- 1 point for each **full** euro of the order. Customers with the level `gold` get 2.
- The levels are `basic` and `gold`. Anything else is an error.

## Using

- 100 points are worth 1 EUR. They are used in steps of 100, and at least 100.
- A customer cannot use more points than the balance, or points that are worth more than the order.

## Time

- Points can be used up to and including day 365 after the day of the purchase.

## Log

- One line for each change, with the id of the customer and the points. No personal data in the log.

Everything that is not allowed raises `ValueError`.
