import unittest
from datetime import datetime,timedelta,timezone
from unittest.mock import Mock
from event_observation import observe,observe_batch
class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.ready=datetime(2026,12,16,15,0,10,tzinfo=timezone.utc)
        t=self.ready.isoformat()
        self.event={"id":"sample","first_seen":t,"mapping_decision_at":t,"issuer_mapping":{"symbol":"TEST","mapping_observed_at":t}}
    def test_window(self):
        anchor=self.ready.replace(second=0)+timedelta(minutes=1)
        bars=[{"symbol":"TEST","timestamp":(anchor+timedelta(minutes=i)).isoformat(),"open":100,"high":102,"low":99,"close":101} for i in range(15)]
        fetch=Mock(return_value=bars)
        end=anchor+timedelta(minutes=15)
        r=observe(self.event,end.isoformat(),fetch)
        fetch.assert_called_once_with("TEST",anchor.isoformat(),end.isoformat())
        self.assertEqual(set(r["horizons"]),{"5","15"})
    def test_unmapped(self):
        fetch=Mock()
        self.assertEqual(observe(dict(self.event,issuer_mapping={}),self.ready.isoformat(),fetch)["status"],"unmapped")
        fetch.assert_not_called()
    def test_pending(self):
        fetch=Mock()
        self.assertEqual(observe(self.event,self.ready.isoformat(),fetch)["status"],"pending")
        fetch.assert_not_called()
    def test_batch_bound(self):
        fetch=Mock(return_value=[])
        events=[dict(self.event,id=str(i)) for i in range(3)]
        self.assertEqual(len(observe_batch(events,(self.ready+timedelta(minutes=5)).isoformat(),fetch,limit=2)),2)
        self.assertEqual(fetch.call_count,2)
