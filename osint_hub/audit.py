"""Audit logging for OSINT Hub.

Every event is appended as one JSON line to logs/osint_hub.log.
Search *content* is never logged: only date, module/source, event type
and result counts.
"""

import json
import os
from datetime import datetime, timezone

LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
LOG_FILE = os.path.join(LOG_DIR, "osint_hub.log")


def log_event(event, **fields):
    """Append one audit event. Never include query/result content."""
    os.makedirs(LOG_DIR, exist_ok=True)
    entry = {"ts": datetime.now(timezone.utc).isoformat(), "event": event}
    entry.update(fields)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
