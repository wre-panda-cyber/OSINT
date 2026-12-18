"""Minimal tests for osint_hub.core: target normalization + image upload validation."""

import unittest

from osint_hub import core

PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
WEBP_BYTES = b"RIFF" + b"\x10\x00\x00\x00" + b"WEBP" + b"VP8 " + b"\x00" * 8


class TestNormalizeTarget(unittest.TestCase):
    def test_empty_input_has_nothing(self):
        t = core.normalize_target()
        self.assertFalse(t["has_any"])
        self.assertEqual(t["name_full"], "")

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
        self.assertEqual(core.normalize_target(website="not a website")["website"], "")


class TestValidateImageUpload(unittest.TestCase):
    def test_png_accepted(self):
        ok, err = core.validate_image_upload("photo.png", PNG_BYTES)
        self.assertTrue(ok, err)

    def test_webp_accepted(self):
        ok, err = core.validate_image_upload("photo.webp", WEBP_BYTES)
        self.assertTrue(ok, err)

    def test_text_file_rejected(self):
        ok, err = core.validate_image_upload("notes.txt", b"hello world, not an image")
        self.assertFalse(ok)
        self.assertTrue(err)

    def test_text_content_with_image_extension_rejected(self):
        ok, err = core.validate_image_upload("notes.png", b"hello world, not an image")
        self.assertFalse(ok)
        self.assertIn("image", err.lower())

    def test_image_extension_but_fake_content_rejected(self):
        ok, err = core.validate_image_upload("fake.png", b"definitely not a png" * 4)
        self.assertFalse(ok)

    def test_bad_extension_rejected(self):
        ok, err = core.validate_image_upload("script.exe", PNG_BYTES)
        self.assertFalse(ok)
        self.assertIn("Extension", err)

    def test_empty_rejected(self):
        ok, err = core.validate_image_upload("a.png", b"")
        self.assertFalse(ok)

    def test_oversize_rejected(self):
        ok, err = core.validate_image_upload("big.png", PNG_BYTES + b"\x00" * 100, max_bytes=16)
        self.assertFalse(ok)
        self.assertIn("volumineux", err)


if __name__ == "__main__":
    unittest.main()
