"""Tests for osint_hub.orchestrator: parallelism, per-source timeout, cache."""

import time
import unittest

from osint_hub import cache, orchestrator


def _sleep_job(key, seconds, cacheable=False):
    def fn():
        time.sleep(seconds)
        return {"ok": True, "slept": seconds}
    job = {"key": key, "module": key, "fn": fn, "args": [], "cacheable": cacheable}
    if cacheable:
        job["cache_key"] = cache.make_key(key, key)
    return job


class TestOrchestrator(unittest.TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_parallel_faster_than_sequential(self):
        jobs = [_sleep_job(f"j{i}", 0.4) for i in range(4)]
        t0 = time.time()
        orchestrator.run_jobs(jobs, max_workers=4)
        par = time.time() - t0
        t0 = time.time()
        orchestrator.run_jobs([_sleep_job(f"s{i}", 0.4) for i in range(4)], max_workers=1)
        seq = time.time() - t0
        self.assertLess(par, seq / 2, f"parallel {par:.2f}s should be much faster than sequential {seq:.2f}s")

    def test_slow_source_does_not_block_others(self):
        jobs = [_sleep_job("slow", 5.0), _sleep_job("fast", 0.1)]
        t0 = time.time()
        results, states = orchestrator.run_jobs(jobs, max_workers=2, per_source_timeout=0.5)
        dt = time.time() - t0
        self.assertLess(dt, 3.0, "slow source must not block the whole run")
        self.assertEqual(states["fast"], "done")
        self.assertTrue(results["fast"]["ok"])
        self.assertEqual(states["slow"], "error")
        self.assertFalse(results["slow"]["ok"])
        self.assertIn("timeout", results["slow"]["error"])

    def test_cacheable_job_served_from_cache(self):
        jobs = [_sleep_job("c1", 0.2, cacheable=True)]
        r1, s1 = orchestrator.run_jobs(jobs, max_workers=1)
        self.assertEqual(s1["c1"], "done")
        r2, s2 = orchestrator.run_jobs([_sleep_job("c1", 5.0, cacheable=True)], max_workers=1)
        self.assertEqual(s2["c1"], "cached")
        self.assertEqual(r2["c1"]["slept"], 0.2)  # cached value, not the 5s job

    def test_progress_callback_reports_states(self):
        seen = []
        jobs = [_sleep_job("p1", 0.1)]
        orchestrator.run_jobs(jobs, max_workers=1, on_progress=lambda k, s: seen.append((k, s)))
        self.assertIn(("p1", "running"), seen)
        self.assertIn(("p1", "done"), seen)


if __name__ == "__main__":
    unittest.main()
