import json, os, hashlib, urllib.request, datetime as dt, pathlib, xml.etree.ElementTree as ET
import numpy as np
ROOT=pathlib.Path("state")
ROOT.mkdir(exist_ok=True)
FILE=ROOT/"events.json"
HORIZONS=(15,30,60,180)
def now(): return dt.datetime.now(dt.timezone.utc)
def collect():
    agent=os.environ.get("SEC_USER_AGENT","")
    if not agent: raise RuntimeError("Configure SEC_USER_AGENT with contact email")
    url="https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&owner=exclude&count=100&output=atom"
    with urllib.request.urlopen(urllib.request.Request(url,headers={"User-Agent":agent}),timeout=30) as r:
        root=ET.fromstring(r.read())
    ns={"a":"http://www.w3.org/2005/Atom"}
    for e in root.findall("a:entry",ns):
        uid=e.findtext("a:id","",ns)
        if not uid: continue
        link=e.find("a:link",ns)
        yield {"id":hashlib.sha256(uid.encode()).hexdigest(),"title":e.findtext("a:title","",ns),"source":"SEC","url":link.get("href","") if link is not None else "", "source_updated":e.findtext("a:updated","",ns),"first_seen":now().isoformat(),"status":"unclassified","outcomes":{}}
def simulate(paths,seed=42):
    a=np.asarray(paths,dtype=float)
    if a.ndim!=2 or len(a)<50 or a.shape[1]!=len(HORIZONS) or not np.isfinite(a).all(): return {"decision":"PASS","reason":"insufficient valid observations"}
    rng=np.random.default_rng(seed)
    samples=a[rng.integers(0,len(a),10000)]
    return {"sample_size":len(a),"simulations":len(samples),"horizons":{str(h):{"p_up":float((samples[:,i]>0).mean()),"p_down":float((samples[:,i]<0).mean()),"mean_return":float(samples[:,i].mean()),"q05":float(np.quantile(samples[:,i],.05))} for i,h in enumerate(HORIZONS)},"decision":"RESEARCH_ONLY"}
def main():
    data=json.loads(FILE.read_text()) if FILE.exists() else {}
    added=0
    for event in collect():
        if event["id"] not in data:
            data[event["id"]]=event
            added+=1
    tmp=FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,indent=2,ensure_ascii=False))
    tmp.replace(FILE)
    (ROOT/"report.json").write_text(json.dumps({"timestamp":now().isoformat(),"new_events":added,"total_events":len(data),"mode":"collection_only","paper_initial_cash":100,"orders":0,"blocker":"Historical intraday prices and classified catalysts not connected"},indent=2))
    print(f"Collected {added} new events; {len(data)} total; no orders.")
if __name__=="__main__": main()
