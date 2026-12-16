"""Local synthetic/research checkpoint. Never publish vendor-derived state."""
import json
import os
import tempfile
from pathlib import Path

def save_checkpoint(path, state, intents):
    """Atomic replacement for a single writer on a persistent local volume."""
    path = Path(path)
    payload = {"version": 1, "state": state, "intents": intents}
    raw = json.dumps(payload, allow_nan=False, sort_keys=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".checkpoint-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def load_checkpoint(path):
    with open(path, encoding="utf-8") as f:
        payload = json.load(f)
    if payload["version"] != 1:
        raise ValueError("unsupported checkpoint version")
    state, intents = payload["state"], payload["intents"]
    ids = [i["id"] for i in intents]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate intent")
    if any(not m["closed"] and k not in ids for k,m in state.get("execution", {}).items()):
        raise ValueError("missing active intent")
    return state, intents
