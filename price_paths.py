"""Research outcomes only; no simulated fills or orders."""
from datetime import timedelta
from math import isfinite
from zoneinfo import ZoneInfo
from sec_metadata import timestamp

HORIZONS=(5,15,30,60,180)
NY=ZoneInfo("America/New_York")
MINUTE=timedelta(minutes=1)

def regular(t):
    x=t.astimezone(NY)
    return x.weekday()<5 and (9,30)<=(x.hour,x.minute)<(16,0)

def outcome(event,bars,observed_at,horizons=HORIZONS, session=None):
    """Bars are start-labelled UTC minutes from a verified source for the mapped symbol.
    Use only completed contiguous bars, same regular session, and entry after mapping.
    Exchange holidays/early closes require source calendar validation upstream.
    """
    observed=timestamp(observed_at)
    mapping=event.get("issuer_mapping",{})
    if not mapping.get("symbol"): return {"status":"unmapped"}
    ready=max(timestamp(event["first_seen"]),timestamp(event["mapping_decision_at"]),timestamp(mapping["mapping_observed_at"]))
    if ready>observed: return {"status":"not_ready"}
    anchor=ready.replace(second=0,microsecond=0)+MINUTE
    if session is not None:
        anchor, close=session
        if anchor<ready or close<=anchor: raise ValueError('invalid session anchor')
    series={}
    for b in bars:
        t=timestamp(b["timestamp"])
        if t.second or t.microsecond or t+MINUTE>observed: continue
        if not regular(t) or t<anchor or (session is not None and t>=close): continue
        if b.get("symbol")!=mapping["symbol"]: continue
        values=tuple(float(b[k]) for k in ("open","high","low","close"))
        o,h,l,c=values
        if not all(isfinite(v) and v>0 for v in values) or l>min(o,c) or h<max(o,c): raise ValueError("invalid OHLC")
        if t in series and series[t]!=values: raise ValueError("conflicting minute bars")
        series[t]=values
    if not series: return {"status":"pending"}
    entry=min(series)
    # No silent late entry within a session; next session requires explicit calendar policy.
    if entry!=anchor: return {"status":"missing_anchor"}
    base=series[entry][0]
    results={}
    for h in horizons:
        times=[entry+i*MINUTE for i in range(h)]
        if any(t not in series or t.astimezone(NY).date()!=entry.astimezone(NY).date() for t in times): continue
        path=[series[t] for t in times]
        results[str(h)]={"return":path[-1][3]/base-1,"mfe":max(v[1] for v in path)/base-1,"mae":min(v[2] for v in path)/base-1,"completed_at":(entry+h*MINUTE).isoformat()}
    return {"status":"complete" if len(results)==len(horizons) else "partial","symbol":mapping["symbol"],"entry_bar":entry.isoformat(),"observed_at":observed.isoformat(),"horizons":results,"research_only":True}
