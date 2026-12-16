"""Ephemeral integration check; never publish vendor data or derived results."""
from datetime import datetime, timezone
import json
from engine import FILE, enrich_events, fetch_symbol_snapshot
from event_observation import observe_batch

def main():
    try:
        events=json.loads(FILE.read_text())
        snapshot=fetch_symbol_snapshot()
        enrich_events(events,snapshot,datetime.now(timezone.utc).isoformat())
        results=observe_batch(events.values(),datetime.now(timezone.utc).isoformat(),limit=10)
        if not results:
            print("Event probe: no mapped events")
            return 1
        if any(r.get("horizons") for r in results.values()):
            print("Event probe: completed event path verified")
        else:
            print("Event probe: mapped events verified; completed paths not yet available")
        return 0
    except Exception as exc:
        print("Event probe failed: "+type(exc).__name__)
        return 1

if __name__=="__main__":
    raise SystemExit(main())
