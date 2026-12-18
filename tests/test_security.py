"""Security tests: token auth on /api/*, loopback-only binding, no secrets in code."""

import os
import re
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestTokenAuth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["OSINT_HUB_TOKEN"] = "test-token-123"
        import app as app_module
        cls.app = app_module.app
        cls.app.config["TESTING"] = True

    @classmethod
    def tearDownClass(cls):
        os.environ.pop("OSINT_HUB_TOKEN", None)

    def setUp(self):
        self.client = self.app.test_client()

    def test_api_routes_refuse_without_token(self):
        os.environ.pop("OSINT_HUB_TOKEN", None)  # fail closed: no token configured
        for method, path, kwargs in [
            ("get", "/api/tools", {}),
            ("post", "/api/search", {"json": {"website": "example.com"}}),
            ("post", "/api/external", {"json": {"tool": "sherlock", "value": "x"}}),
            ("post", "/api/report", {"json": {"format": "json"}}),
            ("post", "/api/astronomy", {"json": {"lat": 1, "lon": 2}}),
            ("post", "/api/photo", {}),
        ]:
            r = getattr(self.client, method)(path, **kwargs)
            self.assertEqual(r.status_code, 503, f"{path} should fail closed without token")
        os.environ["OSINT_HUB_TOKEN"] = "test-token-123"

    def test_api_routes_reject_wrong_token(self):
        for path in ("/api/tools",):
            r = self.client.get(path, headers={"X-API-Token": "wrong"})
            self.assertEqual(r.status_code, 401)
        r = self.client.post("/api/search", json={"website": "example.com"},
                             headers={"Authorization": "Bearer wrong"})
        self.assertEqual(r.status_code, 401)

    def test_api_tools_ok_with_token(self):
        r = self.client.get("/api/tools", headers={"X-API-Token": "test-token-123"})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.get_json()["tools"])
        r = self.client.get("/api/tools", headers={"Authorization": "Bearer test-token-123"})
        self.assertEqual(r.status_code, 200)

    def test_search_rejects_empty_query_even_with_token(self):
        r = self.client.post("/api/search", json={},
                             headers={"X-API-Token": "test-token-123"})
        self.assertEqual(r.status_code, 400)


class TestStaticSecurity(unittest.TestCase):
    def test_never_binds_all_interfaces(self):
        src = open(os.path.join(REPO_ROOT, "app.py")).read()
        self.assertNotIn('host="0.0.0.0"', src)
        self.assertNotIn("host='0.0.0.0'", src)
        self.assertIn('host="127.0.0.1"', src)

    def test_debug_off_by_default(self):
        src = open(os.path.join(REPO_ROOT, "app.py")).read()
        self.assertIn('OSINT_HUB_DEBUG', src)
        self.assertNotIn("debug=True", src)

    def test_no_secret_patterns_in_code(self):
        pattern = re.compile(
            r"(OSINT_HUB_TOKEN|API_TOKEN|SECRET|PASSWORD)\s*=\s*[\"'][^\"']{8,}[\"']",
            re.IGNORECASE,
        )
        for dirpath, dirnames, filenames in os.walk(REPO_ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__", "venv", ".venv")]
            for fn in filenames:
                if fn.endswith((".py", ".html", ".md", ".yml", ".yaml", ".txt", ".json")):
                    path = os.path.join(dirpath, fn)
                    with open(path, encoding="utf-8", errors="ignore") as f:
                        for i, line in enumerate(f, 1):
                            m = pattern.search(line)
                            if m and "$(" not in line and "`" not in line:
                                self.fail(f"possible secret at {path}:{i}: {line.strip()[:60]}")

    def test_all_api_routes_require_token(self):
        src = open(os.path.join(REPO_ROOT, "app.py")).read()
        routes = re.findall(r'@app\.route\("(/api/[^"]+)"[^\n]*\)\n@require_token', src)
        self.assertEqual(
            sorted(routes),
            sorted(["/api/tools", "/api/external", "/api/report", "/api/search",
                    "/api/search/stream", "/api/photo", "/api/astronomy"]),
        )


if __name__ == "__main__":
    unittest.main()
