import unittest
from decimal import Decimal
from paper_risk import size_position
class RiskTests(unittest.TestCase):
    def test_cash_and_stop(self):
        self.assertEqual(size_position(100,100,0,10,9),Decimal("0.500000"))
        self.assertEqual(size_position(100,1,0,10,9),Decimal("0.100000"))
    def test_daily_limit(self):
        self.assertEqual(size_position(100,100,-2,10,9),0)
        self.assertEqual(size_position(100,100,-1.9,10,9),Decimal("0.100000"))
    def test_invalid(self):
        with self.assertRaises(ValueError): size_position(100,100,0,10,11)
