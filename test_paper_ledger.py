import unittest,json
from paper_ledger import initial,apply,equity
class LedgerTests(unittest.TestCase):
    def test_roundtrip(self):
        b=dict(id="1",symbol="X",side="BUY",quantity=2,price=10,fee=.02)
        s=apply(initial(),b)
        self.assertEqual(s["cash"],"79.98")
        self.assertEqual(apply(s,b),s)
        s=json.loads(json.dumps(s))
        self.assertEqual(equity(s,{"X":11}),"101.98")
        s=apply(s,dict(b,id="2",side="SELL",price=11))
        self.assertEqual(s["cash"],"101.96")
        self.assertEqual(s["realized"],"1.96")
    def test_reject(self):
        with self.assertRaises(ValueError):
            apply(initial(),dict(id="1",symbol="X",side="BUY",quantity=20,price=10,fee=0))
