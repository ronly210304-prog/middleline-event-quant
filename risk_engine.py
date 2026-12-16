"""Pure risk sizing; no broker integration or order routing."""
import math

def size_candidate(decision, equity, cash, entry, stop, open_positions=0, daily_loss=0):
    vals=(equity,cash,entry,stop,daily_loss)
    if not all(math.isfinite(x) for x in vals) or equity<=0 or cash<0 or cash>equity or not 0<stop<entry or daily_loss<0 or open_positions<0:
        return {"decision":"PASS","reason":"invalid inputs"}
    if decision.get("decision")!="RESEARCH_CANDIDATE" or open_positions>=4 or daily_loss>=equity*.02:
        return {"decision":"PASS","reason":"risk gate"}
    budget=min(equity*.005,equity*.02-daily_loss)
    # Include provisional 20 bps round-trip friction in planned loss.
    per_share=entry-stop+entry*.002
    qty=math.floor(min(budget/per_share,cash/entry,equity*.25/entry)*1000000)/1000000
    if qty*entry<1:
        return {"decision":"PASS","reason":"below minimum notional"}
    return {"decision":"PAPER_SIZE_ONLY","quantity":qty,"notional":qty*entry,"planned_loss":qty*per_share,"execution_enabled":False}
