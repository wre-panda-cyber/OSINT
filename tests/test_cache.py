"""Tests for osint_hub.cache: TTL behaviour and key derivation."""

import os
import time
import unittest

from osint_hub import cache


class TestCache(unittest.TestCase):
    def setUp(self):
        cache.clear()

    def tearDown(self):
        cache.clear()

    def test_key_is_module_plus_query(self):
        k1 = cache.make_key("web_osint", "example.com")
        k2 = cache.make_key("web_osint", "example.com")
        k3 = cache.make_key("web_osint", "other.com")
        k4 = cache.make_key("email_osint", "example.com")
        self.assertEqual(k1, k2)
        self.assertNotEqual(k1, k3)
        self.assertNotEqual(k1, k4)
        self.assertEqual(len(k1), 40)  # sha1 hex

    def test_set_get_roundtrip(self):
        k = cache.make_key("web_osint", "roundtrip.example")
        cache.set(k, {"ok": True, "n": 3})
        self.assertEqual(cache.get(k), {"ok": True, "n": 3})

    def test_expired_entry_returns_none(self):
        k = cache.make_key("web_osint", "expired.example")
        cache.set(k, {"ok": True})
        self.assertIsNone(cache.get(k, ttl_hours=0))  # TTL 0 => immediately expired
        self.assertIsNotNone(cache.get(k, ttl_hours=24))

    def test_missing_key_returns_none(self):
        self.assertIsNone(cache.get(cache.make_key("x", "missing")))


if __name__ == "__main__":
    unittest.main()
