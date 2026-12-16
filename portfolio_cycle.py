"""In-memory portfolio simulation; no broker or persistence."""
from copy import deepcopy
from paper_execution import step
from paper_ledger import D
from sec_metadata import timestamp

def advance(state,intents,bars,as_of):
    s=deepcopy(state)
    by_id={i["id"]:i for i in intents}
    if len(by_id)!=len(intents): raise ValueError("duplicate intent")
    active=s.get("execution",{})
    if any(not m["closed"] and k not in by_id for k,m in active.items()):
        raise ValueError("missing active intent")
    for bar in sorted(bars,key=lambda b:(timestamp(b["start"]),b["symbol"])):
        cursor=(timestamp(bar["start"]),bar["symbol"])
        watermark=s.get("portfolio_watermark")
        if watermark and cursor<=(timestamp(watermark[0]),watermark[1]): continue
        if timestamp(bar["end"])>timestamp(as_of): continue
        for i in sorted(intents,key=lambda i:(i["id"] not in s.get("execution",{}),timestamp(i["as_of"]),i["id"])):
            if i["symbol"]!=bar["symbol"]: continue
            existing=s.get("execution",{}).get(i["id"])
            if existing is None:
                if len(s["positions"])>=4: continue
                # Conservative cash-based caps; no unrealized profit credited.
                cash=D(s["cash"])
                if D(i["quantity"])*D(bar["open"])*D("1.001")>cash: continue
                if D(i["planned_loss"])>cash*D(".005"): continue
                if D(i["quantity"])*D(bar["open"])*D("1.0005")>cash*D(".25"): continue
                reserved=sum(D(by_id[k]["planned_loss"]) for k,m in s.get("execution",{}).items() if not m["closed"])
                if reserved+D(i["planned_loss"])>cash*D(".02"): continue
            s=step(s,i,bar,as_of)
        s["portfolio_watermark"]=[bar["start"],bar["symbol"]]
    return s
