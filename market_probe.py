"""Read-only connectivity test; never print prices, credentials or response bodies."""
from datetime import datetime, timedelta, timezone
from urllib.error import HTTPError
from market_data import fetch_bars

def main():
    end=datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0)
    start=end-timedelta(days=7)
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
