"""In-memory research audit; callers must have rights to persist observations."""
import math
from sec_metadata import timestamp

def evaluate(predictions, outcomes, as_of):
    cutoff=timestamp(as_of)
    results=[]
    seen=set()
    for p in sorted(predictions,key=lambda x:x["prediction_at"]):
        key=(p["id"],p["horizon"])
        if key in seen: continue
        o=outcomes.get(key)
        if not o or o.get("source_kind")!="observed": continue
        try:
            predicted,entry,available=map(timestamp,(p["prediction_at"],o["entry_at"],o["available_at"]))
            prob=float(p["p_up"])
            ret=float(o["return"])
            horizon=int(p["horizon"])
        except (KeyError,ValueError,TypeError): continue
        if horizon not in (15,30,60,180) or not predicted<=entry<available<cutoff: continue
        if (available-entry).total_seconds()<horizon*60: continue
        if p.get("feed")!=o.get("feed") or not p.get("feed"): continue
        if not math.isfinite(prob) or not 0<=prob<=1 or not math.isfinite(ret) or ret<=-1: continue
        actual=int(ret>0)
        results.append({"id":p["id"],"horizon":horizon,"p_up":prob,"actual":actual,"brier":(prob-actual)**2,"traded":bool(p.get("traded",False))})
        seen.add(key)
    return results

def calibration(rows,horizon):
    subset=[r for r in rows if r["horizon"]==horizon]
    bins=[]
    for i in range(5):
        group=[r for r in subset if min(4,int(r["p_up"]*5))==i]
        if group:
            bins.append({"bin":i,"n":len(group),"forecast":sum(r["p_up"] for r in group)/len(group),"observed":sum(r["actual"] for r in group)/len(group)})
    return {"n":len(subset),"brier":sum(r["brier"] for r in subset)/len(subset) if subset else None,"bins":bins,"nontraded":sum(not r["traded"] for r in subset)}
