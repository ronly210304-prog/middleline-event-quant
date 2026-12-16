import unittest
from datetime import datetime,timedelta,timezone
from price_paths import outcome
class PricePathTests(unittest.TestCase):
    def setUp(self):
        self.ready=datetime(2026,12,16,15,0,10,tzinfo=timezone.utc)
        t=self.ready.isoformat()
        self.event={"first_seen":t,"mapping_decision_at":t,"issuer_mapping":{"symbol":"TEST","mapping_observed_at":t}}
        self.entry=self.ready.replace(second=0)+timedelta(minutes=1)
        self.bars=[{"timestamp":(self.entry+timedelta(minutes=i)).isoformat(),"symbol":"TEST","open":100,"high":102,"low":99,"close":101} for i in range(180)]
    def test_completed_only(self):
        r=outcome(self.event,self.bars,(self.entry+timedelta(minutes=15)).isoformat())
        self.assertEqual(set(r["horizons"]),{"5","15"})
        self.assertAlmostEqual(r["horizons"]["15"]["return"],.01)
        self.assertAlmostEqual(r["horizons"]["15"]["mae"],-.01)
    def test_missing_anchor(self):
        self.assertEqual(outcome(self.event,self.bars[1:],(self.entry+timedelta(minutes=180)).isoformat())["status"],"missing_anchor")
    def test_gap(self):
        r=outcome(self.event,self.bars[:6]+self.bars[7:],(self.entry+timedelta(minutes=180)).isoformat())
        self.assertEqual(set(r["horizons"]),{"5"})
    def test_complete(self):
        self.assertEqual(outcome(self.event,self.bars,(self.entry+timedelta(minutes=180)).isoformat())["status"],"complete")
    def test_wrong_symbol(self):
        self.assertEqual(outcome(self.event,[dict(b,symbol="OTHER") for b in self.bars],(self.entry+timedelta(minutes=180)).isoformat())["status"],"pending")
