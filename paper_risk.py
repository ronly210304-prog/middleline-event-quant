"""Local-only paper risk sizing; no brokerage calls or market data persistence."""
from decimal import Decimal, ROUND_DOWN
def size_position(equity, cash, daily_pnl, entry, stop, risk_fraction="0.005", daily_limit="0.02"):
    e,c,p,x,s,r,d=map(lambda v:Decimal(str(v)),(equity,cash,daily_pnl,entry,stop,risk_fraction,daily_limit))
    if not all(v.is_finite() for v in (e,c,p,x,s,r,d)): raise ValueError("nonfinite")
    if not (e>0 and c>=0 and x>s>0 and 0<r<=d<1): raise ValueError("invalid risk inputs")
    remaining=e*d+p
    if remaining<=0: return Decimal(0)
    budget=min(e*r,remaining)
    return min(c/x,budget/(x-s)).quantize(Decimal("0.000001"),rounding=ROUND_DOWN)
