import unittest
from datetime import datetime,timedelta,timezone
from history_bridge import history_rows
class HistoryBridgeTests(unittest.TestCase):
    def test_maturity(self):
        t=datetime(2026,12,16,14,30,tzinfo=timezone.utc)
        e=dict(id="a",item_codes=["2.02"],first_seen=t.isoformat(),mapping_decision_at=t.isoformat(),issuer_mapping=dict(symbol="X",mapping_observed_at=t.isoformat()))
        o=dict(status="complete",symbol="X",entry_bar=t.isoformat(),observed_at=(t+timedelta(hours=3)).isoformat(),horizons={str(h):{"return":.01,"completed_at":(t+timedelta(minutes=h)).isoformat()} for h in (15,30,60,180)})
        self.assertEqual(history_rows([e],{"a":o},o["observed_at"]),[])
        self.assertEqual(len(history_rows([e,e],{"a":o},(t+timedelta(hours=4)).isoformat())),1)
