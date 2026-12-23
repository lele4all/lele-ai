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

    def test_standard_is_free_from_50(self):
        self.assertEqual(shipping_cost(Decimal("49.99"), "standard", "BR"), Decimal("5.00"))
        self.assertEqual(shipping_cost(Decimal("50.00"), "standard", "BR"), Decimal("0.00"))

    def test_express_keeps_its_price(self):
        self.assertEqual(shipping_cost(Decimal("80.00"), "express", "BR"), Decimal("12.00"))


if __name__ == "__main__":
    unittest.main()
