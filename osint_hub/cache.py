"""Local disk cache with TTL.

Key = sha1(module + normalized query). Default TTL is 24h
(OSINT_HUB_CACHE_TTL_HOURS). Sensitive (person) modules must NOT be cached:
callers pass cacheable=False for them.
"""

import hashlib
import json
import os
import time

CACHE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cache")
DEFAULT_TTL_HOURS = float(os.environ.get("OSINT_HUB_CACHE_TTL_HOURS", "24"))


def make_key(module, query):
    return hashlib.sha1(f"{module}|{query}".encode("utf-8")).hexdigest()


def _path(key):
    return os.path.join(CACHE_DIR, key + ".json")


def get(key, ttl_hours=None):
    """Return the cached value if fresh, else None."""
    ttl = DEFAULT_TTL_HOURS if ttl_hours is None else ttl_hours
    try:
        with open(_path(key), encoding="utf-8") as f:
            data = json.load(f)
        if time.time() - data["ts"] <= ttl * 3600:
            return data["value"]
    except Exception:
        pass
    return None


def set(key, value):
    os.makedirs(CACHE_DIR, exist_ok=True)
    tmp = _path(key) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"ts": time.time(), "value": value}, f, ensure_ascii=False)
    os.replace(tmp, _path(key))


def clear():
    if os.path.isdir(CACHE_DIR):
        for fn in os.listdir(CACHE_DIR):
            if fn.endswith(".json"):
                os.remove(os.path.join(CACHE_DIR, fn))
