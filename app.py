"""Central OSINT investigation platform.

This web interface aggregates open-source OSINT capabilities behind a single
search bar: name / surname, phone, email, website and photo (EXIF/GPS).

Run locally:  python app.py   -> http://127.0.0.1:5000
"""

import hmac
import io
import os
import time
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, jsonify, render_template, request, send_from_directory

from osint_hub import audit, core, report
from osint_hub.modules import (
    astronomy,
    company_osint,
    email_osint,
    external_tools,
    name_osint,
    phone_osint,
    photo_osint,
    web_osint,
)
from osint_hub.registry import list_tools, list_categories

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB photo upload cap
app.config["UPLOAD_FOLDER"] = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)


def _api_token():
    """Secret token read from the environment at each request (never in code)."""
    return os.environ.get("OSINT_HUB_TOKEN", "")


# Person-search modules are DISABLED by default (ethical perimeter, see ETHIQUE.md).
# Enable explicitly with OSINT_HUB_ENABLE_PERSON_MODULES=1 (activation is logged).
PERSON_MODULES = ("name", "company", "email", "phone")
PERSON_TOOLS = ("sherlock", "maigret", "socialscan", "instaloader",
                "holehe", "h8mail", "phoneinfoga")


def person_modules_enabled():
    return os.environ.get("OSINT_HUB_ENABLE_PERSON_MODULES", "0") == "1"


if person_modules_enabled():
    print("⚠️  Modules de recherche de personnes ACTIVÉS (OSINT_HUB_ENABLE_PERSON_MODULES=1) — "
          "usage réservé à un cadre légal strict, voir ETHIQUE.md.")
    audit.log_event("person_modules_enabled", modules=list(PERSON_MODULES))


def require_token(f):
    """Require a valid bearer token on /api/* routes (fail closed)."""
    @wraps(f)
    def wrapper(*args, **kwargs):
        expected = _api_token()
        if not expected:
            return jsonify({"ok": False,
                            "error": "Auth non configurée : définir la variable d'environnement OSINT_HUB_TOKEN."}), 503
        auth = request.headers.get("Authorization", "")
        provided = auth[7:] if auth.startswith("Bearer ") else request.headers.get("X-API-Token", "")
        if not provided or not hmac.compare_digest(provided, expected):
            return jsonify({"ok": False, "error": "Jeton absent ou invalide."}), 401
        return f(*args, **kwargs)
    return wrapper


@app.after_request
def _hardening(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Referrer-Policy"] = "no-referrer"
    resp.headers["Content-Security-Policy"] = (
        "default-src 'self'; img-src 'self' data: blob:; "
        "style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'"
    )
    if request.is_secure:
        resp.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return resp


@app.route("/")
def index():
    return render_template(
        "index.html",
        tools=list_tools(),
        categories=list_categories(),
        person_modules_enabled=person_modules_enabled(),
    )


@app.route("/api/tools")
@require_token
def api_tools():
    return jsonify({
        "tools": list_tools(),
        "categories": list_categories(),
        "runnable": external_tools.RUNNABLE,
        "availability": external_tools.availability(),
    })


@app.route("/api/external", methods=["POST"])
@require_token
def api_external():
    """Run a real OSINT CLI tool (sherlock/maigret/holehe/phoneinfoga)."""
    data = request.get_json(silent=True) or {}
    tool_id = (data.get("tool") or "").strip()
    value = (data.get("value") or "").strip()
    if not tool_id or not value:
        return jsonify({"ok": False, "error": "Paramètres tool et value requis."}), 400
    if tool_id in PERSON_TOOLS and not person_modules_enabled():
        audit.log_event("person_tool_blocked", tool=tool_id)
        return jsonify({"ok": False, "error": "Outil de recherche de personnes désactivé "
                        "(OSINT_HUB_ENABLE_PERSON_MODULES=1 requis, voir ETHIQUE.md)."}), 403
    started = time.time()
    result = external_tools.run(tool_id, value)
    result["elapsed_ms"] = int((time.time() - started) * 1000)
    return jsonify({"ok": result.get("ok", False), "results": result})


@app.route("/api/report", methods=["POST"])
@require_token
def api_report():
    """Build and download a report (JSON or PDF) from the last investigation."""
    data = request.get_json(silent=True) or {}
    fmt = (data.get("format") or "json").lower()
    query = data.get("query") or {}
    results = data.get("results") or {}
    photo = data.get("photo")
    astro = data.get("astronomy")
    purpose = (data.get("purpose") or "").strip()
    if not purpose:
        return jsonify({"ok": False, "error": "Champ 'purpose' (finalité) obligatoire pour tout export."}), 400
    rep = report.build_report(query, results, photo=photo, astro=astro, purpose=purpose)
    audit.log_event("report_export", format=fmt, modules=sorted((rep.get("modules") or {}).keys()))
    if fmt == "pdf":
        try:
            pdf_bytes = report.to_pdf(rep)
        except Exception as exc:  # noqa: BLE001
            return jsonify({"ok": False, "error": f"PDF: {exc}"}), 500
        from flask import Response
        resp = Response(pdf_bytes, mimetype="application/pdf")
        resp.headers["Content-Disposition"] = 'attachment; filename="osint_report.pdf"'
        return resp
    # default JSON
    body = report.to_json(rep)
    from flask import Response
    resp = Response(body.encode("utf-8"), mimetype="application/json")
    resp.headers["Content-Disposition"] = 'attachment; filename="osint_report.json"'
    return resp


def _run_module(module, query, **extra):
    """Invoke a module search function with basic error isolation."""
    started = time.time()
    try:
        result = module.search(query, **extra) if extra else module.search(query)
        result = result or {}
        result.setdefault("module", module.__name__.split(".")[-1])
        result.setdefault("ok", True)
    except Exception as exc:  # noqa: BLE001 - module isolation
        result = {
            "module": module.__name__.split(".")[-1],
            "ok": False,
            "error": str(exc),
        }
    result["elapsed_ms"] = int((time.time() - started) * 1000)
    return result


@app.route("/api/search", methods=["POST"])
@require_token
def api_search():
    data = request.get_json(silent=True) or {}
    target = core.normalize_target(
        first_name=data.get("first_name", ""),
        last_name=data.get("last_name", ""),
        phone=data.get("phone", ""),
        email=data.get("email", ""),
        website=data.get("website", ""),
        username=data.get("username", ""),
    )
    if not target["has_any"]:
        return jsonify({"ok": False, "error": "Aucun critère de recherche fourni."}), 400

    enabled = person_modules_enabled()
    results = {"query": target, "started_at": datetime.now(timezone.utc).isoformat()}
    if not enabled:
        results["disabled_modules"] = {
            m: "désactivé par défaut — OSINT_HUB_ENABLE_PERSON_MODULES=1 requis (voir ETHIQUE.md)"
            for m in PERSON_MODULES
        }

    if target["name_full"] and enabled:
        results["name"] = _run_module(name_osint, target["name_full"])
        results["company"] = _run_module(company_osint, target["name_full"])
    if target["email"] and enabled:
        results["email"] = _run_module(email_osint, target["email"])
    if target["phone"] and enabled:
        results["phone"] = _run_module(phone_osint, target["phone"])
    if target["website"]:
        results["website"] = _run_module(web_osint, target["website"])
    if target["username"] and enabled:
        results.setdefault("name", _run_module(name_osint, target["username"]))

    # Auto-run real OSINT CLI tools when available, using the best target for each.
    avail = external_tools.availability()
    results["external_auto"] = {}
    username_for_cli = target["username"] or (target["name_full"].split()[-1].lower()
                                                if target["name_full"] else "")
    if username_for_cli and enabled:
        for tool_id in ("sherlock", "maigret", "socialscan", "instaloader"):
            if avail.get(tool_id):
                results["external_auto"][tool_id] = external_tools.run(tool_id, username_for_cli)
    if target["email"] and enabled:
        for tool_id in ("holehe", "h8mail"):
            if avail.get(tool_id):
                results["external_auto"][tool_id] = external_tools.run(tool_id, target["email"])
    if target["phone"] and enabled and avail.get("phoneinfoga"):
        results["external_auto"]["phoneinfoga"] = external_tools.run("phoneinfoga", target["phone"])
    if target["website"] and avail.get("dnstwist"):
        results["external_auto"]["dnstwist"] = external_tools.run("dnstwist", target["website"])

    results["finished_at"] = datetime.now(timezone.utc).isoformat()
    audit.log_event(
        "search",
        modules=sorted(k for k in results if k not in ("query", "started_at", "finished_at",
                                                        "disabled_modules", "external_auto")),
        external=sorted(results.get("external_auto", {})),
        result_counts={k: (len(v) if isinstance(v, (list, dict)) else 1)
                       for k, v in results.items() if k not in ("query", "disabled_modules")},
        person_modules=enabled,
    )
    return jsonify({"ok": True, "results": results})


@app.route("/api/photo", methods=["POST"])
@require_token
def api_photo():
    if not person_modules_enabled():
        audit.log_event("photo_blocked")
        return jsonify({"ok": False, "error": "Module photo désactivé par défaut "
                        "(OSINT_HUB_ENABLE_PERSON_MODULES=1 requis, voir ETHIQUE.md)."}), 403
    if "photo" not in request.files:
        return jsonify({"ok": False, "error": "Aucune photo reçue."}), 400
    file = request.files["photo"]
    if not file or not file.filename:
        return jsonify({"ok": False, "error": "Fichier vide."}), 400

    raw = file.read()
    ok, err = core.validate_image_upload(file.filename, raw)
    if not ok:
        return jsonify({"ok": False, "error": err}), 400

    started = time.time()
    try:
        result = photo_osint.analyze(io.BytesIO(raw), file.filename)
        result.setdefault("ok", True)
    except Exception as exc:  # noqa: BLE001
        result = {"ok": False, "error": str(exc)}
    result["elapsed_ms"] = int((time.time() - started) * 1000)
    return jsonify({"ok": True, "results": result})


@app.route("/api/astronomy", methods=["POST"])
@require_token
def api_astronomy():
    data = request.get_json(silent=True) or {}
    lat = data.get("lat")
    lon = data.get("lon")
    date_str = data.get("date")
    try:
        lat = float(lat) if lat is not None else None
        lon = float(lon) if lon is not None else None
    except (TypeError, ValueError):
        return jsonify({"ok": False, "error": "Coordonnées invalides."}), 400
    if lat is None or lon is None:
        return jsonify({"ok": False, "error": "Latitude et longitude requises."}), 400
    started = time.time()
    try:
        result = astronomy.compute(lat, lon, date_str)
        result.setdefault("ok", True)
    except Exception as exc:  # noqa: BLE001
        result = {"ok": False, "error": str(exc)}
    result["elapsed_ms"] = int((time.time() - started) * 1000)
    return jsonify({"ok": True, "results": result})


@app.route("/uploads/<path:filename>")
def uploads(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


if __name__ == "__main__":
    debug = os.environ.get("OSINT_HUB_DEBUG", "0") == "1"
    if debug:
        print("⚠️  MODE DEBUG ACTIVE (OSINT_HUB_DEBUG=1) : ne jamais exposer sur le réseau.")
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=debug)
