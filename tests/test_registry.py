"""Minimal tests for osint_hub.registry (tool catalogue integrity)."""

import unittest

from osint_hub import registry


class TestRegistry(unittest.TestCase):
    def test_tools_non_empty(self):
        tools = registry.list_tools()
        self.assertGreater(len(tools), 0)

    def test_entries_have_required_keys(self):
        for t in registry.list_tools():
            for key in ("id", "name", "category", "url", "desc"):
                self.assertIn(key, t, f"missing key {key} in {t}")
                self.assertTrue(str(t[key]).strip(), f"empty {key} in {t}")

    def test_ids_unique(self):
        ids = [t["id"] for t in registry.list_tools()]
        self.assertEqual(len(ids), len(set(ids)))

    def test_urls_are_http(self):
        for t in registry.list_tools():
            self.assertTrue(t["url"].startswith("https://"), t["url"])

    def test_categories_unique_and_consistent(self):
        cats = registry.list_categories()
        self.assertEqual(len(cats), len(set(cats)))
        expected = []
        for t in registry.list_tools():
            if t["category"] not in expected:
                expected.append(t["category"])
        self.assertEqual(cats, expected)


if __name__ == "__main__":
    unittest.main()
