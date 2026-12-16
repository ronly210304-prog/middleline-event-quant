import unittest
from datetime import datetime,timedelta,timezone
from conditional_research import estimate
class ConditionalTests(unittest.TestCase):
    def test_gates(self):
        q={"id":"q","item_codes":["2.02"],"feed":"iex"}
        self.assertEqual(estimate(q,[],"2026-12-16T00:00:00Z")["decision"],"PASS")
    def test_bootstrap(self):
        q={"id":"q","item_codes":["2.02"],"feed":"iex"}
        start=datetime(2026,9,1,tzinfo=timezone.utc)
        rows=[]
        for i in range(60):
            t=start+timedelta(days=i//2)
            rows.append(dict(q,id=str(i),source_kind="observed",entry_at=t.isoformat(),available_at=(t+timedelta(hours=4)).isoformat(),returns={str(h):.01 for h in (15,30,60,180)}))
        r=estimate(q,rows,"2026-12-16T00:00:00Z")
        self.assertEqual(r["resamples"],10000)
        self.assertAlmostEqual(r["horizons"]["15"]["net_mean"],.008)
        self.assertEqual(estimate(q,rows,"2026-09-02T00:00:00Z")["decision"],"PASS")
