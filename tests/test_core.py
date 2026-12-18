"""Minimal tests for osint_hub.core (input normalization + safe_get)."""

import unittest

from osint_hub import core


class TestNormalizeTarget(unittest.TestCase):
    def test_empty_input_has_nothing(self):
        t = core.normalize_target()
        self.assertFalse(t["has_any"])
        self.assertEqual(t["name_full"], "")
        self.assertEqual(t["email"], "")

    def test_name_joined_and_username_derived(self):
        t = core.normalize_target(first_name="Jean", last_name="Dupont")
        self.assertEqual(t["name_full"], "Jean Dupont")
        self.assertEqual(t["username"], "jeandupont")
        self.assertTrue(t["has_any"])

    def test_valid_email_kept_invalid_dropped(self):
        self.assertEqual(core.normalize_target(email="a.b@example.com")["email"], "a.b@example.com")
        self.assertEqual(core.normalize_target(email="not-an-email")["email"], "")

    def test_website_validation(self):
        self.assertEqual(core.normalize_target(website="example.com")["website"], "example.com")
        self.assertEqual(core.normalize_target(website="https://example.com/path")["website"],
                         "https://example.com/path")
        self.assertEqual(core.normalize_target(website="not a website")["website"], "")

    def test_phone_and_username_passthrough(self):
        t = core.normalize_target(phone="+33612345678", username="jdoe")
        self.assertEqual(t["phone"], "+33612345678")
        self.assertEqual(t["username"], "jdoe")

    def test_whitespace_stripped(self):
        t = core.normalize_target(first_name="  Jean  ", last_name=" Dupont ")
        self.assertEqual(t["name_full"], "Jean Dupont")


class TestSafeGet(unittest.TestCase):
    def test_never_raises_on_unreachable_host(self):
        status, text, ok = core.safe_get("http://127.0.0.1:1/", timeout=2)
        self.assertFalse(ok)
        self.assertIsNone(status)
        self.assertIsInstance(text, str)


if __name__ == "__main__":
    unittest.main()
