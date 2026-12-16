import unittest
from datetime import datetime,timedelta,timezone
from integration_engine import evaluate_event
from paper_ledger import initial
from system_connection import simulate
class SystemTests(unittest.TestCase):
    def test_pipeline(self):
        t="2026-12-16T14:30:00Z"
        e=dict(id="q",feed="iex",item_codes=["2.02"],first_seen=t,mapping_decision_at=t,issuer_mapping=dict(symbol="X",mapping_observed_at=t))
        q=dict(symbol="X",feed="iex",as_of=t,entry=10,stop=9.8)
        a=dict(equity=100,cash=100,open_positions=0,daily_loss=0)
        rows=[]
        for i in range(60):
            x=datetime(2026,9,1,tzinfo=timezone.utc)+timedelta(days=i//2)
            rows.append(dict(id=str(i),feed="iex",item_codes=["2.02"],source_kind="observed",entry_at=x.isoformat(),available_at=(x+timedelta(hours=4)).isoformat(),returns={str(h):.01 for h in (15,30,60,180)}))
        b=dict(symbol="X",feed="iex",start="2026-12-16T14:31:00Z",end="2026-12-16T14:32:00Z",open=9.99,high=10.1,low=9.9,close=10)
        s,ints=simulate(initial(),[evaluate_event(e,rows,t,a,q)],{"X":q},[b],b["end"])
        import tempfile
        from pathlib import Path
        from system_connection import simulate_checkpoint
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "state.json"
            first = simulate_checkpoint(p,[evaluate_event(e,rows,t,a,q)],{"X":q},[b],b["end"])
            self.assertEqual(first,(s,ints))
            self.assertEqual(simulate_checkpoint(p,[],{},[b],b["end"]),first)
            exit_bar = dict(b,start="2026-12-16T15:30:00Z",end="2026-12-16T15:31:00Z")
            closed = simulate_checkpoint(p,[],{},[exit_bar],exit_bar["end"])
            self.assertEqual(len(closed[0]["fills"]),2)
            self.assertEqual(closed[0]["positions"],{})
            self.assertEqual(simulate_checkpoint(p,[],{},[exit_bar],exit_bar["end"]),closed)
        self.assertIn("X",s["positions"])
        self.assertEqual(len(s["fills"]),1)
        self.assertEqual(simulate(s,[],{},[b],b["end"],ints)[0],s)
        s,_=simulate(initial(),[evaluate_event(e,[],t,a,q)],{"X":q},[b],b["end"])
        self.assertEqual(s["fills"],[])

    def test_provider_bars(self):
        from system_connection import execution_bars
        from sec_metadata import timestamp
        t="2026-12-16T14:30:00Z"
        b=dict(symbol="X",feed="iex",timestamp=t,open=10,high=10,low=10,close=10)
        sessions=[(timestamp(t),timestamp("2026-12-16T21:00:00Z"))]
        self.assertEqual(execution_bars([b],t,sessions),[])
        rows=execution_bars([b,b],"2026-12-16T14:31:00Z",sessions)
        self.assertEqual(len(rows),1)
        self.assertEqual(timestamp(rows[0]["end"]),timestamp("2026-12-16T14:31:00Z"))
        self.assertEqual(execution_bars([b],"2026-12-16T14:31:00Z",[]),[])
