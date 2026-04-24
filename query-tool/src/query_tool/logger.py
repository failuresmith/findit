import json
import datetime
from pathlib import Path
from .config import CONFIG_DIR

LOG_FILE = CONFIG_DIR / "logs.jsonl"

def log_event(event_type: str, data: dict):
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    log_entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "event": event_type,
        "data": data
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")
