"""Research decision gate. No order routing."""
import math

def decide(estimate, horizon=60):
    # Horizon must be chosen before observing the event outcome.
    if horizon not in (15,30,60,180):
        raise ValueError("invalid horizon")
    def reject(reason):
        return {"decision":"PASS","reason":reason,"horizon":horizon}
    if estimate.get("decision")!="RESEARCH_ONLY" or estimate.get("events",0)<50 or estimate.get("days",0)<20 or estimate.get("resamples",0)<10000:
        return reject("insufficient validated research")
    try:
        s=estimate["horizons"][str(horizon)]
        p=float(s["p_up"])
        ev=float(s["net_mean"])
        lo,hi=map(float,s["net_mean_ci95"])
    except (KeyError,TypeError,ValueError):
        return reject("missing estimate")
    if not all(map(math.isfinite,(p,ev,lo,hi))) or not 0<=p<=1 or lo>hi:
        return reject("invalid estimate")
    if ev<=0 or lo<=0:
        return reject("net edge not robust")
    return {"decision":"RESEARCH_CANDIDATE","horizon":horizon,"net_mean":ev,"lower_ci":lo,"p_up":p,"execution_enabled":False}
