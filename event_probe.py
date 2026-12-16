"""Ephemeral integration check; never publish vendor data or derived results."""
from datetime import datetime, timezone, timedelta
from session_calendar import fetch_sessions, NY
import json
from engine import FILE
from event_observation import observe_batch
from operation_cycle import cycle
from history_bridge import history_rows
from system_connection import execution_bars, simulate
from paper_ledger import initial
from market_data import fetch_bars

def main():
    try:
        events=json.loads(FILE.read_text())
        # Never reset the observation anchor on each probe.
        if not any(e.get('issuer_mapping',{}).get('symbol') for e in events.values()):
            print('Event probe: durable mapping missing; run collector first')
            return 1
        now=datetime.now(timezone.utc)
        audit=cycle([dict(e,feed='iex') for e in events.values()],[],now.isoformat(),{'equity':100,'cash':100,'open_positions':0,'daily_loss':0})
        if audit['orders'] or audit['candidates']: raise RuntimeError('unexpected empty-history candidate')
        print('Event probe: research cycle abstention verified')
        day=now.astimezone(NY).date()
        sessions=fetch_sessions(day-timedelta(days=14),day+timedelta(days=7))
        if not sessions: raise RuntimeError('empty calendar')
        print('Event probe: exchange calendar received')
        results=observe_batch(events.values(),now.isoformat(),limit=100,sessions=sessions)
        cutoff=datetime.now(timezone.utc).isoformat()
        history=history_rows(events.values(),results,cutoff)
        audit=cycle([dict(e,feed="iex") for e in events.values()],history,cutoff,{"equity":100,"cash":100,"open_positions":0,"daily_loss":0})
        # Read-only smoke test, no quote or trade authorization.
        end=now.replace(second=0,microsecond=0)
        start=end-timedelta(minutes=5)
        raw=[]
        if any(op<=start and end<=cl for op,cl in sessions):
            symbol=next(e["issuer_mapping"]["symbol"] for e in events.values() if e.get("issuer_mapping",{}).get("symbol"))
            raw=fetch_bars(symbol,start.isoformat(),end.isoformat())
        bars=execution_bars(raw,cutoff,sessions)
        state,_=simulate(initial(),audit["journal"],{},bars,cutoff)
        if state["fills"]: raise RuntimeError("unexpected fill without quote")
        print("Event probe: execution bridge abstention verified")
        print("Event probe: observation-to-research bridge executed")
        if not results:
            print("Event probe: no mapped events")
            return 1
        if any(r.get("horizons") for r in results.values()):
            print("Event probe: completed event path verified")
        else:
            print("Event probe: mapped events verified; completed paths not yet available")
        return 0
    except Exception as exc:
        print("Event probe failed: "+type(exc).__name__)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
