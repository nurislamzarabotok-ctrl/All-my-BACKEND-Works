"""Lab 30: a web client for your API.

web/index.html served at /web/, fetch with the token in Authorization, WebSocket for new actions,
text put in with textContent, and CORS that lets only your own pages in.
"""
import re
from pathlib import Path

import pytest

import service

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "web" / "index.html"
GOOD = "http://127.0.0.1:5500"
OTHER = "https://evil.example"


def page() -> str:
    assert PAGE.exists(), "make web/index.html (part A)"
    return PAGE.read_text(encoding="utf-8")


def script() -> str:
    """The JavaScript of the page: inline <script> blocks and any local .js files in web/."""
    code = " ".join(re.findall(r"<script[^>]*>(.*?)</script>", page(), flags=re.S))
    for js in (ROOT / "web").glob("*.js"):
        code += " " + js.read_text(encoding="utf-8")
    return code


# A and B. The page and its requests

def test_page_is_served(client):
    r = client.get("/web/")
    assert r.status_code == 200, "mount web/ in app/main.py: app.mount(\"/web\", StaticFiles(directory=WEB, html=True), name=\"web\")"
    assert "text/html" in r.headers["content-type"]
    assert "<script" in r.text, "the page has no <script>"


def test_fetch_sends_the_token():
    code = script()
    assert "fetch(" in code, "use fetch(...) for the requests"
    assert "Authorization" in code and "Bearer" in code, "send the token: headers[\"Authorization\"] = `Bearer ${token}`"
    assert "/api/v1" in code, "call the /api/v1 addresses"
    assert "/auth/token" in code, "log in with POST /api/v1/auth/token"


def test_websocket_for_new_actions():
    code = script()
    assert "new WebSocket(" in code, "open a WebSocket for new actions (part C)"
    assert "/ws/" in code, f"the WebSocket address is /api/v1/ws/{service.ITEMS}/<id>?token=..."
    assert "token=" in code, "the WebSocket gets the token in ?token="


def test_text_never_goes_in_as_html():
    code = script()
    bad = re.findall(r"(?:innerHTML|outerHTML)\s*\+?=\s*(?![\"'`]\s*[\"'`])[^;\n]*|insertAdjacentHTML|document\.write", code)
    assert not bad, f"user text must go in with textContent, not as HTML: {bad[:3]}"
    assert "textContent" in code


# E. CORS

def test_cors_setting():
    from app.config import Settings

    origins = Settings(_env_file=None, secret_key="x" * 32).cors_origins
    assert GOOD in origins, f"cors_origins in app/config.py must have {GOOD} by default, it has {origins}"


def test_cors_lets_your_page_in(client):
    r = client.options(f"/api/v1/{service.ITEMS}", headers={
        "Origin": GOOD, "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type"})
    assert r.status_code == 200, f"the browser asks first (OPTIONS) and got {r.status_code}: add CORSMiddleware (part E)"
    assert r.headers.get("access-control-allow-origin") == GOOD
    allowed = r.headers.get("access-control-allow-headers", "").lower()
    assert "authorization" in allowed, "allow_headers must let Authorization through"


def test_cors_keeps_other_pages_out(client):
    r = client.get(f"/api/v1/{service.ITEMS}", headers={"Origin": OTHER})
    assert r.headers.get("access-control-allow-origin") not in (OTHER, "*"), (
        "any page on the internet may read your API now: list only your own addresses, not \"*\""
    )
