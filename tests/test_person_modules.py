"""Tests: person-search modules are disabled by default (ethical perimeter)."""

import os
import unittest


class TestPersonModulesGating(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["OSINT_HUB_TOKEN"] = "test-token-123"
        os.environ.pop("OSINT_HUB_ENABLE_PERSON_MODULES", None)
        import app as app_module
        cls.app = app_module.app
        cls.app.config["TESTING"] = True

    def setUp(self):
        os.environ.pop("OSINT_HUB_ENABLE_PERSON_MODULES", None)
        self.client = self.app.test_client()
        self.h = {"X-API-Token": "test-token-123"}

    def test_person_modules_disabled_by_default(self):
        r = self.client.post("/api/search",
                             json={"first_name": "Jean", "last_name": "Dupont",
                                   "email": "j@example.com", "website": "example.com"},
                             headers=self.h)
        self.assertEqual(r.status_code, 200)
        res = r.get_json()["results"]
        self.assertIn("disabled_modules", res)
        for m in ("name", "company", "email", "phone"):
            self.assertIn(m, res["disabled_modules"])
            self.assertNotIn(m, res)
        # public-source module still works
        self.assertIn("website", res)

    def test_photo_blocked_by_default(self):
        r = self.client.post("/api/photo", headers=self.h)
        self.assertEqual(r.status_code, 403)

    def test_person_tool_blocked_by_default(self):
        r = self.client.post("/api/external", json={"tool": "sherlock", "value": "someone"},
                             headers=self.h)
        self.assertEqual(r.status_code, 403)

    def test_enabled_flag_activates(self):
        os.environ["OSINT_HUB_ENABLE_PERSON_MODULES"] = "1"
        try:
            self.assertTrue(self.app and __import__("app").person_modules_enabled())
            r = self.client.post("/api/photo", headers=self.h)
            self.assertNotEqual(r.status_code, 403)  # 400 (no file) proves the gate is open
            self.assertEqual(r.status_code, 400)
            r2 = self.client.post("/api/search", json={"website": "example.com"}, headers=self.h)
            self.assertNotIn("disabled_modules", r2.get_json()["results"])
        finally:
            os.environ.pop("OSINT_HUB_ENABLE_PERSON_MODULES", None)


if __name__ == "__main__":
    unittest.main()
