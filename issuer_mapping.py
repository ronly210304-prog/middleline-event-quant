"""Resolve only unambiguous SEC archive CIKs; current symbols are not historical proof."""
import re
from urllib.parse import urlparse
from sec_metadata import timestamp

def issuer_cik(event):
    u=urlparse(event.get("url",""))
    if u.scheme!="https" or u.hostname!="www.sec.gov": return None
    m=re.fullmatch(r"/Archives/edgar/data/(\d+)/(\d{18})/(\d{10}-\d{2}-\d{6})-index\.html?",u.path)
    if not m or m[2]!=m[3].replace("-","") or m[3]!=event.get("accession"): return None
    title=re.search(r"\((\d{10})\)\s*\(Filer\)\s*$",event.get("title",""))
    if not title or int(title[1])!=int(m[1]): return None
    return str(int(m[1]))

def build_snapshot(payload, observed_at):
    t=timestamp(observed_at).isoformat()
    mapping={}
    for row in payload.values():
        cik=str(int(row["cik_str"]))
        symbol=row["ticker"].strip().upper()
        if re.fullmatch(r"[A-Z][A-Z0-9.-]{0,14}",symbol):
            mapping.setdefault(cik,set()).add(symbol)
    return {"observed_at":t,"symbols":{k:sorted(v) for k,v in mapping.items()}}

def resolve(event,snapshot,decision_at):
    cik=issuer_cik(event)
    if not cik: return {"cik":None,"symbol":None,"reason":"ambiguous issuer"}
    if timestamp(snapshot["observed_at"])>timestamp(decision_at):
        return {"cik":cik,"symbol":None,"reason":"future mapping"}
    symbols=snapshot["symbols"].get(cik,[])
    return {"cik":cik,"symbol":symbols[0] if len(symbols)==1 else None,
            "mapping_observed_at":snapshot["observed_at"],
            "reason":"unique current mapping" if len(symbols)==1 else "missing or multiple symbols",
            "historical_trade_eligible":False}
