"""Simulation only. Bars must be completed, authorized observations."""
from decimal import Decimal
from copy import deepcopy
from datetime import timedelta
from paper_ledger import apply,D
from sec_metadata import timestamp

def step(state, intent, bar, as_of):
    s=deepcopy(state)
    symbol=intent["symbol"]
    start,end,now=map(timestamp,(bar["start"],bar["end"],as_of))
    decision=timestamp(intent["as_of"])
    if bar["symbol"]!=symbol or bar["feed"]!=intent["feed"] or not decision<start<end<=now or end-start!=timedelta(minutes=1):
        return s
    o,h,l,c=map(D,(bar["open"],bar["high"],bar["low"],bar["close"]))
    if not 0<l<=min(o,c)<=max(o,c)<=h: raise ValueError("invalid OHLC")
    stop=D(intent["stop"])
    if stop<=0: raise ValueError("invalid stop")
    key=intent["id"]
    meta=s.setdefault("execution",{})
    if key in meta and meta[key]["closed"]: return s
    slip=Decimal("0.0005")
    fee_rate=Decimal("0.0005")
    if key not in meta:
        if intent["decision"]!="PAPER_SIZE_ONLY" or symbol in s["positions"] or start-decision>timedelta(minutes=2): return s
        price=o*(1+slip)
        q=D(intent["quantity"])
        if price<=stop or q<=0 or q*price*(1+fee_rate)>D(s["cash"]): return s
        # Recheck risk against actual simulated fill, including costs.
        if q*(price-stop+price*Decimal(".002"))>D(intent["planned_loss"]): return s
        s=apply(s,dict(id=key+":buy",symbol=symbol,side="BUY",quantity=q,price=price,fee=q*price*fee_rate))
        s["execution"][key]={"entered":bar["start"],"last_end":None,"closed":False}
    m=s["execution"][key]
    if m["last_end"] and start<timestamp(m["last_end"]): return s
    deadline=timestamp(m["entered"])+timedelta(minutes=int(intent["horizon"]))
    if l<=stop or end>=deadline:
        price=(min(o,stop) if l<=stop else c)*(1-slip)
        q=D(s["positions"][symbol]["quantity"])
        s=apply(s,dict(id=key+":sell",symbol=symbol,side="SELL",quantity=q,price=price,fee=q*price*fee_rate))
        s["execution"][key]["closed"]=True
    s["execution"][key]["last_end"]=bar["end"]
    return s
