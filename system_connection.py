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
