import unittest
from paper_ledger import initial
from portfolio_cycle import advance
class PortfolioTests(unittest.TestCase):
    def test_shared_cash(self):
        t="2026-12-16T14:30:00Z"
        intents=[dict(id=x,symbol=x,feed="iex",as_of=t,stop=9.99,quantity=2,planned_loss=.45,horizon=60,decision="PAPER_SIZE_ONLY") for x in ("A","B")]
        bars=[dict(symbol=x,feed="iex",start="2026-12-16T14:31:00Z",end="2026-12-16T14:32:00Z",open=10,high=10.1,low=10,close=10) for x in ("A","B")]
        s=advance(initial(),intents,bars,bars[0]["end"])
        self.assertEqual(len(s["positions"]),1)
        self.assertIn("portfolio_watermark",s)
        self.assertGreaterEqual(float(s["cash"]),0)
        self.assertEqual(advance(s,intents,bars,bars[0]["end"]),s)
