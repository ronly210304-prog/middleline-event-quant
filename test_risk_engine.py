import unittest
from risk_engine import size_candidate
class RiskTests(unittest.TestCase):
    def test_size(self):
        r=size_candidate({"decision":"RESEARCH_CANDIDATE"},100,100,10,9.8)
        self.assertEqual(r["decision"],"PAPER_SIZE_ONLY")
        self.assertLessEqual(r["planned_loss"],.5)
        self.assertLessEqual(r["notional"],25)
    def test_limits(self):
        d={"decision":"RESEARCH_CANDIDATE"}
        for kw in ({"open_positions":4},{"daily_loss":2}):
            self.assertEqual(size_candidate(d,100,100,10,9.8,**kw)["decision"],"PASS")
        self.assertEqual(size_candidate({},100,100,10,9.8)["decision"],"PASS")
