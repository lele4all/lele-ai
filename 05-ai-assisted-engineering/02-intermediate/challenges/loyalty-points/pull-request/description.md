# Add loyalty points

Implements the complete loyalty points feature.

- `earn` calculates the points of an order, with double points for higher levels.
- `redeem` pays a part of an order with points, and validates the input.
- `is_valid` handles the expiration after 365 days.
- `log_line` gives a clear line for the application log, so that the support can find a customer quickly.

All requirements are covered by tests, and all tests pass.
