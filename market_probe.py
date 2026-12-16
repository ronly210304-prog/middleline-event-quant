"""Read-only connectivity test; never print prices, credentials or response bodies."""
import os
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from market_data import fetch_bars

def main():
    missing=[name for name in ("APCA_API_KEY_ID","APCA_API_SECRET_KEY") if not os.environ.get(name,"").strip()]
    if missing:
        print("Market data probe: missing repository secrets: "+", ".join(missing))
        return 1
    end=datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    start=end-timedelta(days=4)
    try:
        rows=fetch_bars("SPY",start.isoformat(),end.isoformat())
        if not rows:
            print("Market data probe: no bars returned")
            return 1
        print("Market data probe: authenticated minute bars received (IEX)")
        return 0
    except HTTPError as exc:
        print(f"Market data probe: HTTP {exc.code}")
        return 1
    except Exception as exc:
        print(f"Market data probe: {type(exc).__name__}")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
