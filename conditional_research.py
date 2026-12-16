"""Research-only estimates. Inputs must be authorized observed outcomes, not fixtures."""
import numpy as np
from sec_metadata import timestamp

HORIZONS=(15,30,60,180)

def estimate(query, records, as_of, cost=0.002, seed=42):
    cutoff=timestamp(as_of)
    if not np.isfinite(cost) or cost<0: raise ValueError("invalid cost")
    tags=tuple(sorted(set(query.get("item_codes",[]))))
    groups={}
    seen=set()
    for r in sorted(records,key=lambda x:x["id"]):
        if r["id"]==query["id"] or r["id"] in seen: continue
        if not tags or tuple(sorted(set(r.get("item_codes",[]))))!=tags: continue
        if r.get("source_kind")!="observed": continue
        if timestamp(r["available_at"])>=cutoff: continue
        if timestamp(r["entry_at"])>=timestamp(r["available_at"]): continue
        if r.get("feed")!=query.get("feed") or not r.get("feed"): continue
        try: row=[float(r["returns"][str(h)]) for h in HORIZONS]
        except (KeyError,TypeError,ValueError): continue
        if not np.isfinite(row).all() or min(row)<=-1: continue
        seen.add(r["id"])
        day=timestamp(r["entry_at"]).date().isoformat()
        groups.setdefault(day,[]).append(row)
    n=len(seen)
    if n<50 or len(groups)<20:
        return {"decision":"PASS","reason":"insufficient independent history","events":n,"days":len(groups)}
    a=np.asarray([row for g in groups.values() for row in g])
    # Equal-day weighting prevents a single crowded news day dominating inference.
    daily=np.asarray([np.mean(np.asarray(g)-cost,axis=0) for g in groups.values()])
    rng=np.random.default_rng(seed)
    boot=daily[rng.integers(0,len(daily),size=(10000,len(daily)))].mean(axis=1)
    stats={}
    for i,h in enumerate(HORIZONS):
        p=np.mean([np.mean(np.asarray(g)[:,i]>0) for g in groups.values()])
        reversal=None if i==0 else float(np.mean([np.mean((np.asarray(g)[:,i-1]>0)&(np.asarray(g)[:,i]<0)) for g in groups.values()]))
        stats[str(h)]={"p_up":float(p),"net_mean":float(daily[:,i].mean()),"net_mean_ci95":[float(x) for x in np.quantile(boot[:,i],[.025,.975])],"joint_up_then_down":reversal}
    return {"decision":"RESEARCH_ONLY","events":n,"days":len(groups),"resamples":10000,"horizons":stats}
