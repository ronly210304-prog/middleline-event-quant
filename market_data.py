"""Optional personal research adapter. Never publish provider bars or derived data."""
import json, os, re
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from sec_metadata import timestamp

def fetch_bars(symbol,start,end,opener=urlopen):
    if not re.fullmatch(r"[A-Z][A-Z0-9.-]{0,14}",symbol): raise ValueError("invalid symbol")
    if timestamp(start)>=timestamp(end): raise ValueError("invalid window")
    key=os.environ.get("APCA_API_KEY_ID","").strip()
    secret=os.environ.get("APCA_API_SECRET_KEY","").strip()
    if not key or not secret: raise RuntimeError("missing market data credentials")
    params={"symbols":symbol,"timeframe":"1Min","start":start,"end":end,"feed":"iex","adjustment":"raw","limit":1000}
    result=[]
    seen=set()
    for _ in range(10):
        req=Request("https://data.alpaca.markets/v2/stocks/bars?"+urlencode(params),headers={"APCA-API-KEY-ID":key,"APCA-API-SECRET-KEY":secret})
        with opener(req,timeout=20) as response:
            payload=json.load(response)
        for b in (payload.get("bars") or {}).get(symbol,[]):
            t=timestamp(b["t"])
            if timestamp(start)<=t<timestamp(end):
                result.append({"symbol":symbol,"timestamp":t.isoformat(),"open":b["o"],"high":b["h"],"low":b["l"],"close":b["c"],"feed":"iex"})
        token=payload.get("next_page_token")
        if not token: return result
        if token in seen: raise RuntimeError("repeated pagination token")
        seen.add(token)
        params["page_token"]=token
    raise RuntimeError("pagination limit reached")
