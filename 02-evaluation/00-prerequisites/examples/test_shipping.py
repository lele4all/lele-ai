import unittest
from decimal import Decimal

from shipping import standard_shipping


class StandardShipping(unittest.TestCase):
    def test_small_order_pays(self):
        self.assertEqual(standard_shipping(Decimal("20.00")), Decimal("4.90"))

    def test_large_order_is_free(self):
        self.assertEqual(standard_shipping(Decimal("80.00")), Decimal("0.00"))

    def test_order_of_exactly_50_is_free(self):
        self.assertEqual(standard_shipping(Decimal("50.00")), Decimal("0.00"))


if __name__ == "__main__":
    unittest.main()
