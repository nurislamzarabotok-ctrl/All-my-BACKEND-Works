"""Lab 34: ready for Render.

Postgres driver, the database address Render gives, a health check that names the commit,
no secrets in git, and the live address in README.md.
"""
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def requirements() -> list[str]:
    path = ROOT / "requirements.txt"
    assert path.exists(), "requirements.txt is missing"
    return [line.split("#")[0].strip().lower() for line in path.read_text().splitlines()]


# A. The code is ready for Postgres

def test_psycopg_in_requirements():
    names = [re.split(r"[\[<>=~ ]", line)[0] for line in requirements() if line]
    assert "psycopg" in names, "add psycopg[binary] to requirements.txt: Render installs only what is listed there"


@pytest.mark.parametrize("given", ["postgresql://user:pass@dpg-abc-a/db", "postgres://user:pass@dpg-abc-a/db"])
def test_render_address_gets_the_driver(given):
    from app.config import Settings

    url = Settings(database_url=given, secret_key="x" * 32).database_url
    assert url == "postgresql+psycopg://user:pass@dpg-abc-a/db", (
        f"{given} became {url}: add the use_psycopg validator to app/config.py"
    )


def test_sqlite_address_stays():
    from app.config import Settings

    assert Settings(database_url="sqlite:///auction.db", secret_key="x" * 32).database_url == "sqlite:///auction.db"


def test_engine_checks_connections():
    from app.database import engine

    assert engine.pool._pre_ping, "create_engine(..., pool_pre_ping=True) in app/database.py"


def test_python_version_file():
    path = ROOT / ".python-version"
    assert path.exists(), "make .python-version next to requirements.txt with one line: 3.14"
    assert re.fullmatch(r"3\.1[3-9](\.\d+)?", path.read_text().strip()), "one line, for example 3.14"


# B. /health says which code runs

def test_health_commit_on_your_pc(client, monkeypatch):
    monkeypatch.delenv("RENDER_GIT_COMMIT", raising=False)
    body = client.get("/health").json()
    assert body.get("status") == "ok"
    assert body.get("commit") == "local", f'/health must have "commit": "local" when RENDER_GIT_COMMIT is not set, got {body}'


def test_health_commit_on_render(client, monkeypatch):
    monkeypatch.setenv("RENDER_GIT_COMMIT", "3f9a2c1d8e7b6a5f4e3d2c1b0a9f8e7d6c5b4a39")
    body = client.get("/health").json()
    assert body.get("commit") == "3f9a2c1", f"the first 7 characters of RENDER_GIT_COMMIT, got {body.get('commit')}"


# C. Nothing secret in git, the live address in README

def git_files() -> list[str]:
    try:
        out = subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        pytest.skip("git is not available")
    if out.returncode != 0:
        pytest.skip("not a git repository")
    return out.stdout.splitlines()


def test_no_secrets_or_databases_in_git():
    bad = [f for f in git_files() if Path(f).name == ".env" or f.endswith((".db", ".sqlite3"))]
    assert not bad, f"these must not be in git (git rm --cached <file>): {bad}"


def test_live_address_in_readme():
    top = (ROOT / "README.md").read_text().split("<!-- lab")[0]
    assert re.search(r"https://[a-z0-9-]+\.onrender\.com", top), (
        "write your Render address in the top part of README.md: Live: https://<name>.onrender.com"
    )
