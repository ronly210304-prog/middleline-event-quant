"""Point-in-time SEC filing metadata. No current ticker mapping for historical trades."""
from datetime import datetime, timezone
import re

ITEMS={"1.01":"material_agreement","1.02":"agreement_termination","2.01":"acquisition_disposition","2.02":"earnings","2.03":"debt","2.05":"restructuring","2.06":"impairment","3.02":"equity_issuance","4.01":"auditor_change","5.02":"management_change","8.01":"other"}
def timestamp(value):
    t=datetime.fromisoformat(value.replace("Z","+00:00"))
    if t.tzinfo is None: raise ValueError("timezone required")
    return t.astimezone(timezone.utc)

def normalize_submissions(payload, observed_at):
    """Only filings already accepted at observation; acceptance is not dissemination."""
    observed=timestamp(observed_at)
    recent=payload["filings"]["recent"]
    keys=("accessionNumber","form","acceptanceDateTime","items")
    if len({len(recent[k]) for k in keys})!=1: raise ValueError("misaligned SEC columns")
    cik=str(int(payload["cik"]))
    result={}
    for accession,form,accepted,items in zip(*(recent[k] for k in keys)):
        if form not in ("8-K","8-K/A"): continue
        if not re.fullmatch(r"\d{10}-\d{2}-\d{6}",accession): continue
        try: t=timestamp(accepted)
        except (ValueError,AttributeError): continue
        if t>observed: continue
        codes=sorted(set(re.findall(r"\b\d\.\d{2}\b",items or "")))
        result[accession]={"accession":accession,"cik":cik,"accepted_at":t.isoformat(),"observed_at":observed.isoformat(),"form":form,"amendment":form.endswith("/A"),"item_codes":codes,"catalysts":[ITEMS.get(c,"unclassified") for c in codes],"direction":None,"strength":None,"historical_trade_eligible":False}
    return list(result.values())
