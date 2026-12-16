import unittest
from datetime import datetime,timedelta,timezone
from session_calendar import session_anchor
from event_observation import observe
class CalendarTests(unittest.TestCase):
    def test_next_session(self):
        ready=datetime(2026,12,18,22,tzinfo=timezone.utc)
        a=datetime(2026,12,21,14,30,tzinfo=timezone.utc)
        b=a+timedelta(hours=6,minutes=30)
        self.assertEqual(session_anchor(ready,[(a,b)]),(a,b))
    def test_early_close(self):
        a=datetime(2026,11,27,14,30,tzinfo=timezone.utc)
        b=a+timedelta(hours=3,minutes=30)
        ready=b-timedelta(minutes=11)
        t=ready.isoformat()
        event={"first_seen":t,"mapping_decision_at":t,"issuer_mapping":{"symbol":"TEST","mapping_observed_at":t}}
        def fetch(symbol,start,end):
            self.assertEqual(end,b.isoformat())
            return [{"symbol":symbol,"timestamp":(ready+timedelta(minutes=i)).isoformat(),"open":100,"high":101,"low":99,"close":100} for i in range(1,30)]
        result=observe(event,(b+timedelta(hours=1)).isoformat(),fetch,[(a,b)])
        self.assertEqual(set(result["horizons"]),{"5"})
