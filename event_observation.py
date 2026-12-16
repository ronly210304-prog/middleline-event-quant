"""Read-only event research; never persist or print vendor prices or derived outcomes."""
from datetime import timedelta
from sec_metadata import timestamp
from price_paths import outcome, regular, HORIZONS
from market_data import fetch_bars

def observe(event, as_of, fetch=fetch_bars, sessions=None):
    mapping=event.get("issuer_mapping",{})
    symbol=mapping.get("symbol")
    if not symbol: return {"status":"unmapped"}
    now=timestamp(as_of)
    ready=max(timestamp(event["first_seen"]),timestamp(event["mapping_decision_at"]),timestamp(mapping["mapping_observed_at"]))
    anchor=ready.replace(second=0,microsecond=0)+timedelta(minutes=1)
    session=None
    if sessions is not None:
        from session_calendar import session_anchor
        session=session_anchor(ready,sessions)
        if session is None: return {'status':'calendar_unavailable'}
        anchor,close=session
    if not regular(anchor): return {"status":"outside_session"}
    end=min(anchor+timedelta(minutes=max(HORIZONS)),now.replace(second=0,microsecond=0))
    if session is not None: end=min(end,close)
    if end<=anchor: return {"status":"pending"}
    bars=fetch(symbol,anchor.isoformat(),end.isoformat())
    return outcome(event,bars,now.isoformat(),session=session)

def observe_batch(events,as_of,fetch=fetch_bars,limit=20,sessions=None):
    """Explicit bounded batch, in memory only; no order calls."""
    if not 1<=limit<=100: raise ValueError("invalid limit")
    results={}
    for event in sorted(events,key=lambda e:e["first_seen"]):
        if len(results)>=limit: break
        if not event.get("issuer_mapping",{}).get("symbol"): continue
        results[event["id"]]=observe(event,as_of,fetch,sessions)
    return results
