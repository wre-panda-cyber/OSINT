"""Benchmark for the parallel orchestrator (tools/bench.py).

Measures, with a set of fictive jobs (simulated latency, no network):
  1. sequential execution (max_workers=1), cold cache
  2. parallel execution (OSINT_HUB_MAX_WORKERS, default 4), cold cache
  3. parallel execution, warm cache (TTL hit)

Writes the measured numbers to PERF.md. No claim without measurement.
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from osint_hub import cache, orchestrator  # noqa: E402

FAKE_LATENCIES = [1.2, 0.9, 0.7, 0.5, 0.4, 0.3]  # seconds, fictive sources


def _fake_job(i):
    def fn():
        time.sleep(FAKE_LATENCIES[i])
        return {"ok": True, "n": i}
    return {"key": f"src{i}", "module": f"fake{i}", "fn": fn, "args": [],
            "cacheable": True, "cache_key": cache.make_key(f"fake{i}", f"q{i}")}


def run(label, max_workers, use_cache):
    if not use_cache:
        cache.clear()
    jobs = [_fake_job(i) for i in range(len(FAKE_LATENCIES))]
    t0 = time.time()
    results, states = orchestrator.run_jobs(jobs, max_workers=max_workers)
    dt = time.time() - t0
    print(f"{label:<42} {dt:6.2f}s  states={list(states.values())}")
    return dt


def main():
    cache.clear()
    seq = run("sequential (max_workers=1), cold cache", 1, use_cache=False)
    par = run(f"parallel (max_workers={orchestrator.DEFAULT_MAX_WORKERS}), cold cache",
              orchestrator.DEFAULT_MAX_WORKERS, use_cache=False)
    warm = run(f"parallel (max_workers={orchestrator.DEFAULT_MAX_WORKERS}), warm cache",
               orchestrator.DEFAULT_MAX_WORKERS, use_cache=True)
    speedup = seq / par if par else float("nan")
    md = f"""# PERF.md — mesures de performance (tools/bench.py)

Jeu de requêtes fictives : {len(FAKE_LATENCIES)} sources simulées, latences {FAKE_LATENCIES} s.
Somme séquentielle théorique : {sum(FAKE_LATENCIES):.2f}s.

| Scénario | Temps mesuré |
|---|---|
| Séquentiel (max_workers=1), cache froid | {seq:.2f}s |
| Parallèle (max_workers={orchestrator.DEFAULT_MAX_WORKERS}), cache froid | {par:.2f}s |
| Parallèle (max_workers={orchestrator.DEFAULT_MAX_WORKERS}), cache chaud (TTL) | {warm:.2f}s |

Gain mesuré (froid) : **x{speedup:.2f}** vs séquentiel. Cache chaud : x{seq / warm:.1f}.

Config : `OSINT_HUB_MAX_WORKERS` (défaut 4), `OSINT_HUB_SOURCE_TIMEOUT` (défaut 10s),
`OSINT_HUB_CACHE_TTL_HOURS` (défaut 24h), `OSINT_HUB_MIN_INTERVAL` (défaut 0.5s/host),
`OSINT_HUB_BACKOFF_BASE` (défaut 1s). Les modules sensibles (personnes) ne sont jamais mis en cache.

Reproduire : `python3 tools/bench.py`
"""
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "PERF.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"PERF.md written -> {path}")


if __name__ == "__main__":
    main()
