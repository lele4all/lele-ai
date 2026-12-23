import unittest
from decimal import Decimal

from shipping import shipping_cost


class Shipping(unittest.TestCase):
    def test_prices(self):
        self.assertEqual(shipping_cost(Decimal("30.00"), "standard", "BR"), Decimal("5.00"))
        self.assertEqual(shipping_cost(Decimal("30.00"), "express", "PT"), Decimal("12.00"))

    def test_free_shipping(self):
        self.assertEqual(shipping_cost(Decimal("100.00"), "standard", "BR"), Decimal("0.00"))

    def test_unknown_methods_are_handled_gracefully(self):
        self.assertEqual(shipping_cost(Decimal("30.00"), "drone", "BR"), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
