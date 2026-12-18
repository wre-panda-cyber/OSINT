"""Shared helpers for input normalization and common formatting."""

import os
import re
import threading
import time
from urllib.parse import urlparse

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}$")
URL_RE = re.compile(r"^(https?://)?[A-Za-z0-9.\-]+\.[A-Za-z]{2,}(/.*)?$")


def normalize_target(first_name="", last_name="", phone="", email="", website="", username=""):
    """Clean and consolidate the search criteria into a single target dict."""
    first_name = (first_name or "").strip()
    last_name = (last_name or "").strip()
    phone = (phone or "").strip()
    email = (email or "").strip()
    website = (website or "").strip()
    username = (username or "").strip()

    name_full = " ".join(part for part in (first_name, last_name) if part).strip()

    if website and not URL_RE.match(website):
        website = ""  # invalid -> ignore rather than crash

    if email and not EMAIL_RE.match(email):
        email = ""

    if not username and name_full:
        username = (first_name + last_name).lower()

    return {
        "first_name": first_name,
        "last_name": last_name,
        "name_full": name_full,
        "phone": phone,
        "email": email,
        "website": website,
        "username": username,
        "has_any": any([name_full, phone, email, website, username]),
    }


MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB

# Magic bytes (stdlib only) -> allowed extensions
_IMAGE_MAGICS = [
    (b"\x89PNG\r\n\x1a\n", {".png"}),
    (b"\xff\xd8\xff", {".jpg", ".jpeg"}),
    (b"GIF87a", {".gif"}),
    (b"GIF89a", {".gif"}),
    (b"BM", {".bmp"}),
    (b"II*\x00", {".tif", ".tiff"}),
    (b"MM\x00*", {".tif", ".tiff"}),
]
_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff", ".webp"}


def validate_image_upload(filename, raw, max_bytes=MAX_UPLOAD_BYTES):
    """Validate an uploaded photo: size, extension and magic bytes.

    Returns (ok, error_message). Pure stdlib (no PIL needed) so it can run
    before the heavier EXIF pipeline and in tests.
    """
    if not raw:
        return False, "Fichier vide."
    if len(raw) > max_bytes:
        return False, f"Fichier trop volumineux (max {max_bytes // (1024 * 1024)} Mo)."
    ext = os.path.splitext(filename or "")[1].lower()
    if ext not in _IMAGE_EXTS:
        return False, f"Extension non autorisée: {ext or '(aucune)'}."
    head = raw[:16]
    is_webp = head[:4] == b"RIFF" and head[8:12] == b"WEBP"
    is_image = is_webp or any(head.startswith(m) for m, _ in _IMAGE_MAGICS)
    if not is_image:
        return False, "Le fichier n'est pas une image reconnue (magic bytes)."
    return True, ""


# Per-host rate limiting + exponential backoff on 429/5xx.
_host_lock = threading.Lock()
_host_last = {}
MIN_INTERVAL = float(os.environ.get("OSINT_HUB_MIN_INTERVAL", "0.5"))   # seconds between calls to the same host
BACKOFF_BASE = float(os.environ.get("OSINT_HUB_BACKOFF_BASE", "1"))     # 1s, 2s, 4s...
RETRY_STATUSES = (429, 500, 502, 503, 504)


def safe_get(url, timeout=8, headers=None, max_retries=2, **kwargs):
    """requests.get wrapper that never raises; returns (status, text, ok).

    Applies a per-host minimum interval (rate limit) and retries with
    exponential backoff on 429/5xx responses.
    """
    import requests

    hdrs = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"}
    if headers:
        hdrs.update(headers)
    host = urlparse(url).netloc
    attempt = 0
    while True:
        with _host_lock:
            wait = _host_last.get(host, 0) + MIN_INTERVAL - time.time()
            if wait > 0:
                time.sleep(wait)
            _host_last[host] = time.time()
        try:
            resp = requests.get(url, timeout=timeout, headers=hdrs, **kwargs)
        except Exception as exc:  # noqa: BLE001
            return None, str(exc), False
        if resp.status_code in RETRY_STATUSES and attempt < max_retries:
            time.sleep(BACKOFF_BASE * (2 ** attempt))
            attempt += 1
            continue
        return resp.status_code, resp.text, True
