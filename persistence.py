"""Local checkpoint primitive. Not a license to persist vendor data."""
import hashlib,json,os,tempfile
from pathlib import Path

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode("utf-8")

def save(path,state,*,authorized=False):
    if authorized is not True: raise PermissionError("storage authorization required")
    path=Path(path)
    payload={"version":1,"state":state}
    envelope={"payload":payload,"sha256":hashlib.sha256(canonical(payload)).hexdigest()}
    data=canonical(envelope)
    fd,tmp=tempfile.mkstemp(prefix=".checkpoint-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp,path)
        if os.name=="posix":
            d=os.open(path.parent,os.O_RDONLY)
            try: os.fsync(d)
            finally: os.close(d)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def load(path):
    envelope=json.loads(Path(path).read_bytes())
    payload=envelope["payload"]
    if hashlib.sha256(canonical(payload)).hexdigest()!=envelope["sha256"]:
        raise ValueError("checkpoint checksum mismatch")
    if payload["version"]!=1 or not isinstance(payload["state"],dict):
        raise ValueError("unsupported checkpoint")
    return payload["state"]
