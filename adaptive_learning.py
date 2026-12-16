"""Research-only probability correction from matured out-of-sample predictions."""
import math
from adaptive_memory import evaluate

def calibrate(p, horizon, predictions, outcomes, as_of, feed):
    p=float(p)
    if not math.isfinite(p) or not 0<=p<=1: raise ValueError("invalid probability")
    rows=evaluate([x for x in predictions if x.get("feed")==feed],outcomes,as_of)
    bucket=min(4,int(p*5))
    group=[r for r in rows if r["horizon"]==horizon and min(4,int(r["p_up"]*5))==bucket]
    n=len(group)
    if n<30:
        return {"raw":p,"adjusted":p,"n":n,"status":"INSUFFICIENT_HISTORY"}
    residual=sum(r["actual"]-r["p_up"] for r in group)/n
    adjusted=max(0.,min(1.,p+residual*n/(n+50)))
    return {"raw":p,"adjusted":adjusted,"n":n,"status":"RESEARCH_CALIBRATION"}
