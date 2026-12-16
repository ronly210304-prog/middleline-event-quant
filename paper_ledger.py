"""Pure simulated ledger; supplied fills are not broker orders."""
from decimal import Decimal
from copy import deepcopy

def D(x):
    d=Decimal(str(x))
    if not d.is_finite(): raise ValueError("nonfinite")
    return d

def initial():
    return {"cash":"100","positions":{},"realized":"0","fills":[]}

def apply(state, fill):
    s=deepcopy(state)
    fid=fill["id"]
    if not isinstance(fid,str) or not fid: raise ValueError("fill id")
    if any(f["id"]==fid for f in s["fills"]): return s
    symbol=fill["symbol"]
    q,p,fee=map(D,(fill["quantity"],fill["price"],fill["fee"]))
    if q<=0 or p<=0 or fee<0 or not symbol: raise ValueError("invalid fill")
    cash=D(s["cash"])
    pos=s["positions"].get(symbol)
    if fill["side"]=="BUY":
        if pos or len(s["positions"])>=4 or q*p+fee>cash: raise ValueError("buy rejected")
        s["positions"][symbol]={"quantity":str(q),"basis":str(q*p+fee)}
        cash-=q*p+fee
    elif fill["side"]=="SELL":
        if not pos or q!=D(pos["quantity"]): raise ValueError("full close required")
        proceeds=q*p-fee
        if proceeds<0: raise ValueError("negative proceeds")
        cash+=proceeds
        s["realized"]=str(D(s["realized"])+proceeds-D(pos["basis"]))
        del s["positions"][symbol]
    else: raise ValueError("invalid side")
    s["cash"]=str(cash)
    s["fills"].append({"id":fid,"symbol":symbol,"side":fill["side"],"quantity":str(q),"price":str(p),"fee":str(fee)})
    return s

def equity(state, marks):
    total=D(state["cash"])
    for symbol,pos in state["positions"].items():
        p=D(marks[symbol])
        if p<=0: raise ValueError("invalid mark")
        total+=D(pos["quantity"])*p
    return str(total)
