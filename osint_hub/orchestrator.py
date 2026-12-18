"""Parallel module orchestration.

- runs module jobs with a ThreadPoolExecutor limited to N workers
  (OSINT_HUB_MAX_WORKERS, default 4)
- enforces a per-source timeout (OSINT_HUB_SOURCE_TIMEOUT seconds, default 10):
  a slow source returns a partial error result and never blocks the others
- caches non-sensitive results on disk via osint_hub.cache (TTL 24h default)
- reports per-source progress (pending/running/done/error/cached) through an
  optional on_progress(key, state) callback (used by the SSE endpoint)
"""

import concurrent.futures
import os
import time

from . import cache as cache_mod

DEFAULT_MAX_WORKERS = max(1, int(os.environ.get("OSINT_HUB_MAX_WORKERS", "4")))
DEFAULT_SOURCE_TIMEOUT = float(os.environ.get("OSINT_HUB_SOURCE_TIMEOUT", "10"))


def _safe_call(job):
    started = time.time()
    try:
        result = job["fn"](*job.get("args", ()), **job.get("kwargs", {})) or {}
        result.setdefault("module", job.get("module", job["key"]))
        result.setdefault("ok", True)
    except Exception as exc:  # noqa: BLE001 - module isolation
        result = {"module": job.get("module", job["key"]), "ok": False, "error": str(exc)}
    result["elapsed_ms"] = int((time.time() - started) * 1000)
    return result


def run_jobs(jobs, max_workers=None, per_source_timeout=None, on_progress=None):
    """Run jobs in parallel. Returns (results, states).

    jobs: list of {"key", "fn", "args", "kwargs", "module", "cacheable", "cache_key"}
    """
    max_workers = max_workers or DEFAULT_MAX_WORKERS
    if per_source_timeout is None:
        per_source_timeout = DEFAULT_SOURCE_TIMEOUT

    results, states = {}, {j["key"]: "pending" for j in jobs}

    def set_state(key, state):
        states[key] = state
        if on_progress:
            on_progress(key, state)

    ex = concurrent.futures.ThreadPoolExecutor(max_workers=max_workers)
    try:
        futs = {}
        for j in jobs:
            key = j["key"]
            ckey = j.get("cache_key")
            if j.get("cacheable") and ckey:
                hit = cache_mod.get(ckey)
                if hit is not None:
                    results[key] = hit
                    set_state(key, "cached")
                    continue
            set_state(key, "running")
            futs[ex.submit(_safe_call, j)] = j
        for fut, j in futs.items():
            key = j["key"]
            try:
                res = fut.result(timeout=per_source_timeout)
                results[key] = res
                set_state(key, "done" if res.get("ok") else "error")
                if j.get("cacheable") and j.get("cache_key"):
                    cache_mod.set(j["cache_key"], res)
            except concurrent.futures.TimeoutError:
                fut.cancel()
                results[key] = {"module": j.get("module", key), "ok": False,
                                 "error": f"timeout après {per_source_timeout}s (résultat partiel)"}
                set_state(key, "error")
            except Exception as exc:  # noqa: BLE001
                results[key] = {"module": j.get("module", key), "ok": False, "error": str(exc)}
                set_state(key, "error")
    finally:
        # Do NOT wait for stragglers: a timed-out source must not block the response.
        ex.shutdown(wait=False, cancel_futures=True)
    return results, states
