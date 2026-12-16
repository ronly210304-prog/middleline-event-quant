import unittest
from datetime import datetime,timedelta,timezone
from integration_engine import evaluate_event
class IntegrationTests(unittest.TestCase):
    def test_flow(self):
        t="2026-12-16T14:30:00Z"
        e=dict(id="q",feed="iex",item_codes=["2.02"],first_seen=t,mapping_decision_at=t,issuer_mapping=dict(symbol="X",mapping_observed_at=t))
        a=dict(equity=100,cash=100,open_positions=0,daily_loss=0)
        q=dict(symbol="X",feed="iex",as_of=t,entry=10,stop=9.8)
        self.assertEqual(evaluate_event(e,[],t,a,q)["decision"],"PASS")
        start=datetime(2026,9,1,tzinfo=timezone.utc)
        rows=[]
        for i in range(60):
            x=start+timedelta(days=i//2)
            rows.append(dict(id=str(i),feed="iex",item_codes=["2.02"],source_kind="observed",entry_at=x.isoformat(),available_at=(x+timedelta(hours=4)).isoformat(),returns={str(h):.01 for h in (15,30,60,180)}))
        result=evaluate_event(e,rows,t,a,q)
        self.assertEqual(result["decision"],"PAPER_SIZE_ONLY")
        self.assertFalse(result["execution_enabled"])
        self.assertEqual(evaluate_event(e,rows,t,a,dict(q,as_of="2026-12-16T14:31:00Z"))["decision"],"PASS")
