"""Pure research orchestration. No orders, persistence or market requests."""
from conditional_research import estimate
from decision_engine import decide
from risk_engine import size_candidate
from sec_metadata import timestamp

def evaluate_event(event, history, as_of, account, quote=None, horizon=60):
    result={"id":event["id"],"as_of":as_of,"decision":"PASS","execution_enabled":False}
    mapping=event.get("issuer_mapping",{})
    symbol=mapping.get("symbol")
    if not symbol or not event.get("feed"):
        return dict(result,reason="missing mapping or feed")
    try:
        ready=max(timestamp(event["first_seen"]),timestamp(event["mapping_decision_at"]),timestamp(mapping["mapping_observed_at"]))
        now=timestamp(as_of)
    except (KeyError,ValueError,TypeError):
        return dict(result,reason="invalid event timestamps")
    if ready>now: return dict(result,reason="future event")
    research=estimate(event,history,as_of)
    decision=decide(research,horizon)
    result.update(research=research,signal=decision,symbol=symbol)
    if decision["decision"]!="RESEARCH_CANDIDATE":
        return dict(result,reason=decision["reason"])
    if not quote or quote.get("symbol")!=symbol or quote.get("feed")!=event["feed"]:
        return dict(result,reason="missing matched quote")
    try:
        qt=timestamp(quote["as_of"])
        if qt<ready or not 0<=(now-qt).total_seconds()<=60:
            return dict(result,reason="stale or future quote")
        if symbol in account.get("symbols",[]):
            return dict(result,reason="duplicate position")
        sizing=size_candidate(decision,account["equity"],account["cash"],quote["entry"],quote["stop"],account["open_positions"],account["daily_loss"])
    except (KeyError,ValueError,TypeError):
        return dict(result,reason="invalid sizing inputs")
    return dict(result,decision=sizing["decision"],sizing=sizing)
