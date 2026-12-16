import os,json
from datetime import datetime,date,time,timedelta,timezone
from zoneinfo import ZoneInfo
from urllib.request import Request,urlopen
from urllib.parse import urlencode
NY=ZoneInfo("America/New_York")
def fetch_sessions(start,end,opener=urlopen):
    if not 0<=(end-start).days<=31: raise ValueError("calendar window")
    headers={"APCA-API-KEY-ID":os.environ["APCA_API_KEY_ID"],"APCA-API-SECRET-KEY":os.environ["APCA_API_SECRET_KEY"]}
    req=Request("https://paper-api.alpaca.markets/v2/calendar?"+urlencode({"start":start.isoformat(),"end":end.isoformat()}),headers=headers)
    with opener(req,timeout=20) as response: rows=json.load(response)
    sessions=[]
    for row in rows:
        d=date.fromisoformat(row["date"])
        a=datetime.combine(d,time.fromisoformat(row["open"]),NY).astimezone(timezone.utc)
        b=datetime.combine(d,time.fromisoformat(row["close"]),NY).astimezone(timezone.utc)
        if not start<=d<=end or a>=b: raise ValueError("invalid session")
        sessions.append((a,b))
    return sorted(sessions)
def session_anchor(ready,sessions):
    anchor=ready.replace(second=0,microsecond=0)+timedelta(minutes=1)
    for a,b in sorted(sessions):
        if anchor<b: return max(a,anchor),b
    return None
