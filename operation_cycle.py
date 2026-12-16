"""Research cycle; no fills or vendor persistence."""
from integration_engine import evaluate_event
from sec_metadata import timestamp

def cycle(events, history, as_of, account, quotes=None, limit=100):
    if not 1<=limit<=100: raise ValueError("invalid limit")
    now=timestamp(as_of)
    quotes=quotes or {}
    journal=[]
    seen=set()
    for e in sorted(events,key=lambda x:(timestamp(x["first_seen"]),x["id"]),reverse=True):
        if len(journal)>=limit: break
        if e["id"] in seen or timestamp(e["first_seen"])>now: continue
        seen.add(e["id"])
        symbol=e.get("issuer_mapping",{}).get("symbol")
        result=evaluate_event(e,history,as_of,account,quotes.get(symbol))
        journal.append(result)
    # Candidates are independent research proposals, not simultaneous allocations.
    return {"as_of":as_of,"mode":"research_only","orders":0,"evaluated":len(journal),
            "candidates":sum(x["decision"]=="PAPER_SIZE_ONLY" for x in journal),
            "journal":journal,"execution_enabled":False}
