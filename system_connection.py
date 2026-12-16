"""Explicit research-to-simulation bridge; never sends orders."""
from sec_metadata import timestamp
from portfolio_cycle import advance

def intents_from(journal,quotes,horizon=60):
    if horizon!=60: raise ValueError("only fixed 60-minute policy supported")
    result=[]
    for row in journal:
        if row["decision"]!="PAPER_SIZE_ONLY": continue
        q=quotes[row["symbol"]]
        if q["symbol"]!=row["symbol"] or not 0<=(timestamp(row["as_of"])-timestamp(q["as_of"])).total_seconds()<=60:
            raise ValueError("quote mismatch")
        s=row["sizing"]
        result.append(dict(id=row["id"],symbol=row["symbol"],feed=q["feed"],as_of=row["as_of"],stop=q["stop"],quantity=s["quantity"],planned_loss=s["planned_loss"],horizon=horizon,decision="PAPER_SIZE_ONLY"))
    return result

def simulate(state,journal,quotes,bars,as_of,prior_intents=()):
    intents={i["id"]:i for i in prior_intents}
    for i in intents_from(journal,quotes):
        if i["id"] in intents and intents[i["id"]]!=i: raise ValueError("conflicting intent")
        intents[i["id"]]=i
    return advance(state,list(intents.values()),bars,as_of),list(intents.values())


def execution_bars(raw,as_of,sessions):
    """Convert completed IEX minutes within verified regular sessions."""
    from datetime import timedelta
    now=timestamp(as_of)
    result={}
    for b in raw:
        if b.get("feed")!="iex": continue
        start=timestamp(b["timestamp"])
        end=start+timedelta(minutes=1)
        if start.second or start.microsecond or end>now: continue
        if not any(op<=start and end<=cl for op,cl in sessions): continue
        row=dict(symbol=b["symbol"],feed="iex",start=start.isoformat(),end=end.isoformat(),**{k:b[k] for k in ("open","high","low","close")})
        key=(start,b["symbol"])
        if key in result and result[key]!=row: raise ValueError("conflicting bar")
        result[key]=row
    return [result[k] for k in sorted(result)]


def simulate_checkpoint(path, journal, quotes, bars, as_of):
    """Single-writer local simulation; caller must authorize data retention."""
    from pathlib import Path
    from paper_checkpoint import load_checkpoint, save_checkpoint
    from paper_ledger import initial
    path = Path(path)
    state, intents = load_checkpoint(path) if path.exists() else (initial(), [])
    state, intents = simulate(state, journal, quotes, bars, as_of, intents)
    save_checkpoint(path, state, intents)
    return state, intents
