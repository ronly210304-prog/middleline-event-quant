import unittest
from paper_ledger import initial
from paper_execution import step
class ExecutionTests(unittest.TestCase):
    def test_gap_stop(self):
        i=dict(id="e",symbol="X",feed="iex",as_of="2026-12-16T14:30:00Z",stop=9.8,quantity=1,planned_loss=.5,horizon=60,decision="PAPER_SIZE_ONLY")
        b=dict(symbol="X",feed="iex",start="2026-12-16T14:31:00Z",end="2026-12-16T14:32:00Z",open=10,high=10.1,low=9.9,close=10)
        self.assertEqual(step(initial(),i,b,b["start"]),initial())
        s=step(initial(),i,b,b["end"])
        self.assertIn("X",s["positions"])
        self.assertEqual(step(s,i,b,b["end"]),s)
        b.update(start=b["end"],end="2026-12-16T14:33:00Z",open=9,high=9.1,low=8.9,close=9)
        s=step(s,i,b,b["end"])
        self.assertNotIn("X",s["positions"])
        self.assertLess(float(s["realized"]),-1)
        self.assertEqual(step(s,i,b,b["end"]),s)
