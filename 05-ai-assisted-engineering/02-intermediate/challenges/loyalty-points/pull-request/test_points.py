import unittest
from datetime import date
from decimal import Decimal

from points import earn, is_valid, log_line, redeem


class Points(unittest.TestCase):
    def test_earn(self):
        self.assertEqual(earn(Decimal("30.00"), "basic"), 30)
        self.assertEqual(earn(Decimal("30.00"), "gold"), 60)

    def test_redeem(self):
        self.assertEqual(redeem(500, 200, Decimal("30.00")), (Decimal("28.00"), 300))

    def test_redeem_needs_enough_points(self):
        with self.assertRaises(ValueError):
            redeem(100, 200, Decimal("30.00"))

    def test_redeem_uses_steps_of_100(self):
        with self.assertRaises(ValueError):
            redeem(500, 150, Decimal("30.00"))

    def test_points_expire(self):
        self.assertTrue(is_valid(date(2027, 1, 1), date(2027, 2, 1)))
        self.assertFalse(is_valid(date(2027, 1, 1), date(2028, 6, 1)))

    def test_log_line(self):
        self.assertIn("50 points", log_line({"id": 7, "email": "ana@example.com"}, 50))


if __name__ == "__main__":
    unittest.main()
