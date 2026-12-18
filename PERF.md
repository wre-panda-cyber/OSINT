# PERF.md — mesures de performance (tools/bench.py)

Jeu de requêtes fictives : 6 sources simulées, latences [1.2, 0.9, 0.7, 0.5, 0.4, 0.3] s.
Somme séquentielle théorique : 4.00s.

| Scénario | Temps mesuré |
|---|---|
| Séquentiel (max_workers=1), cache froid | 4.01s |
| Parallèle (max_workers=4), cache froid | 1.20s |
| Parallèle (max_workers=4), cache chaud (TTL) | 0.00s |

Gain mesuré (froid) : **x3.33** vs séquentiel. Cache chaud : x25770.9.

Config : `OSINT_HUB_MAX_WORKERS` (défaut 4), `OSINT_HUB_SOURCE_TIMEOUT` (défaut 10s),
`OSINT_HUB_CACHE_TTL_HOURS` (défaut 24h), `OSINT_HUB_MIN_INTERVAL` (défaut 0.5s/host),
`OSINT_HUB_BACKOFF_BASE` (défaut 1s). Les modules sensibles (personnes) ne sont jamais mis en cache.

Reproduire : `python3 tools/bench.py`
