"""Tests for external_tools input validation (argument-injection guard).

The module is loaded directly from its file path so the tests do not require
the heavy optional deps pulled in by osint_hub.modules.__init__.
"""

import importlib.util
import os
import unittest

_MOD_PATH = os.path.join(
    os.path.dirname(__file__), "..", "osint_hub", "modules", "external_tools.py"
)
_spec = importlib.util.spec_from_file_location("external_tools_under_test", _MOD_PATH)
external_tools = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(external_tools)


class TestRunValidation(unittest.TestCase):
    def test_value_starting_with_dash_rejected(self):
        for tool in ("sherlock", "maigret", "holehe", "h8mail", "phoneinfoga", "instaloader", "dnstwist"):
            res = external_tools.run(tool, "--no-color")
            self.assertFalse(res["ok"], tool)
            self.assertIn("-", res["error"])

    def test_value_dash_only_rejected(self):
        res = external_tools.run("sherlock", "-")
        self.assertFalse(res["ok"])

    def test_unknown_tool_rejected(self):
        res = external_tools.run("not-a-tool", "someone")
        self.assertFalse(res["ok"])

    def test_normal_value_not_rejected_by_validation(self):
        # sherlock is not installed here -> error must be "not installed", not the dash guard
        res = external_tools.run("sherlock", "someuser")
        self.assertFalse(res["ok"])
        self.assertNotIn("commencer par", res.get("error", ""))


if __name__ == "__main__":
    unittest.main()
