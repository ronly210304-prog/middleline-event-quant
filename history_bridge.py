"""Ephemeral conversion only; never publish vendor-derived history."""
from sec_metadata import timestamp
from math import isfinite

def history_rows(events, observations, as_of, feed="iex"):
    now=timestamp(as_of)
    rows=[]
    seen=set()
    for e in events:
        key=e["id"]
        if key in seen: continue
        o=observations.get(key,{})
        if o.get("status")!="complete" or o.get("symbol")!=e.get("issuer_mapping",{}).get("symbol"): continue
        entry=timestamp(o["entry_bar"])
        available=timestamp(o["observed_at"])
        ready=max(timestamp(e["first_seen"]),timestamp(e["mapping_decision_at"]),timestamp(e["issuer_mapping"]["mapping_observed_at"]))
        if not ready<=entry<available<now: continue
        hs=o["horizons"]
        if any(str(h) not in hs for h in (15,30,60,180)): continue
        if any(not entry<timestamp(hs[str(h)]["completed_at"])<=available or (timestamp(hs[str(h)]["completed_at"])-entry).total_seconds()!=h*60 for h in (15,30,60,180)): continue
        returns={str(h):float(hs[str(h)]["return"]) for h in (15,30,60,180)}
        if not all(isfinite(v) and v>=-1 for v in returns.values()): continue
        rows.append(dict(id=key,feed=feed,item_codes=e["item_codes"],source_kind="observed",entry_at=entry.isoformat(),available_at=available.isoformat(),returns=returns))
        seen.add(key)
    return rows
