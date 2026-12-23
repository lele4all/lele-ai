import unittest
from decimal import Decimal

from shipping import shipping_cost


class Shipping(unittest.TestCase):
    def test_prices(self):
        self.assertEqual(shipping_cost(Decimal("30.00"), "standard", "BR"), Decimal("5.00"))
        self.assertEqual(shipping_cost(Decimal("30.00"), "express", "PT"), Decimal("12.00"))

    def test_other_countries_are_refused(self):
        with self.assertRaises(ValueError):
            shipping_cost(Decimal("30.00"), "standard", "DE")

    def test_unknown_methods_are_refused(self):
        with self.assertRaises(ValueError):
            shipping_cost(Decimal("30.00"), "drone", "BR")


if __name__ == "__main__":
    unittest.main()
