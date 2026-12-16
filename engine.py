import json, os, hashlib, urllib.request, datetime as dt, pathlib, xml.etree.ElementTree as ET
import numpy as np
import re
from sec_metadata import timestamp, ITEMS
from issuer_mapping import build_snapshot, resolve
import urllib.error
ROOT=pathlib.Path("state")
ROOT.mkdir(exist_ok=True)
FILE=ROOT/"events.json"
HORIZONS=(15,30,60,180)
def now(): return dt.datetime.now(dt.timezone.utc)
def collect():
    agent=os.environ.get("SEC_USER_AGENT","").strip()
    if not agent: raise RuntimeError("Configure SEC_USER_AGENT with contact email")
    url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&owner=exclude&count=100&output=atom"
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":agent}),timeout=30) as r:
        root=ET.fromstring(r.read())
    ns={"a":"http://www.w3.org/2005/Atom"}
    for e in root.findall("a:entry",ns):
        uid=e.findtext("a:id","",ns)
        if not uid: continue
        link=e.find("a:link",ns)
        event = parse_entry(e, ns, now())
        if event is not None: yield event
def parse_entry(e, ns, observed):
    uid=e.findtext("a:id","",ns)
    link=e.find("a:link",ns)
    url=link.get("href","") if link is not None else ""
    match=re.search(r"\d{10}-\d{2}-\d{6}",uid+" "+url)
    if not match: return None
    updated=e.findtext("a:updated","",ns)
    try:
        if timestamp(updated)>observed: return None
    except (ValueError, AttributeError): return None
    summary=e.findtext("a:summary","",ns)
    codes=sorted(set(re.findall(r"\bItem\s+(\d\.\d{2})\b",summary,re.I)))
    accession=match.group()
    return {"id":hashlib.sha256(uid.encode()).hexdigest(),"accession":accession,
            "title":e.findtext("a:title","",ns),"source":"SEC","url":url,
            "source_updated":updated,"first_seen":observed.isoformat(),
            "item_codes":codes,"catalysts":[ITEMS.get(c,"unclassified") for c in codes],
            "status":"classified" if codes else "unclassified","outcomes":{},
            "historical_trade_eligible":False,"direction":None,"strength":None}

def simulate(paths,seed=42):
    a=np.asarray(paths,dtype=float)
    if a.ndim!=2 or len(a)<50 or a.shape[1]!=len(HORIZONS) or not np.isfinite(a).all(): return {"decision":"PASS","reason":"insufficient valid observations"}
    rng=np.random.default_rng(seed)
    samples=a[rng.integers(0,len(a),10000)]
    return {"sample_size":len(a),"simulations":len(samples),"horizons":{str(h):{"p_up":float((samples[:,i]>0).mean()),"p_down":float((samples[:,i]<0).mean()),"mean_return":float(samples[:,i].mean()),"q05":float(np.quantile(samples[:,i],.05))} for i,h in enumerate(HORIZONS)},"decision":"RESEARCH_ONLY"}
def enrich_events(data, snapshot, decision_at):
    """Prospective enrichment only; never rewrite original observation or outcomes."""
    for event in data.values():
        if event.get("issuer_mapping",{}).get("symbol"): continue
        if timestamp(event["first_seen"])>timestamp(decision_at): continue
        event["issuer_mapping"]=resolve(event,snapshot,decision_at)
        event["mapping_decision_at"]=decision_at
    return sum(bool(e.get("issuer_mapping",{}).get("symbol")) for e in data.values())

def fetch_symbol_snapshot():
    agent=os.environ["SEC_USER_AGENT"].strip()
    url="https://www.sec.gov/files/company_tickers.json"
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":agent}),timeout=30) as r:
        payload=json.load(r)
    return build_snapshot(payload,now().isoformat())

def main():
    data=json.loads(FILE.read_text()) if FILE.exists() else {}
    added=0
    seen={v.get("accession") for v in data.values() if v.get("accession")}
    for event in collect():
        if event["id"] not in data and event["accession"] not in seen:
            data[event["id"]]=event
            seen.add(event["accession"])
            added+=1
    mapping_error=None
    try:
        snapshot=fetch_symbol_snapshot()
        enrich_events(data,snapshot,now().isoformat())
    except (OSError, ValueError, KeyError, TypeError) as exc:
        mapping_error=type(exc).__name__
    mapped=sum(bool(e.get("issuer_mapping",{}).get("symbol")) for e in data.values())
    tmp=FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False))
    tmp.replace(FILE)
    (ROOT/"report.json").write_text(json.dumps({"timestamp":now().isoformat(),"new_events":added,"total_events":len(data),"mapped_events":mapped,"mapping_error":mapping_error,"mode":"collection_only","paper_initial_cash":100,"orders":0,"blocker":"Historical intraday prices and classified catalysts not connected"},indent=2))
    print(f"Collected {added} new events; {len(data)} total; no orders.")
if __name__=="__main__": main()
