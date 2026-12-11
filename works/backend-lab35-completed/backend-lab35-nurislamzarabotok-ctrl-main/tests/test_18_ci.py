"""Lab 35: tests on GitHub, versions and releases.

A workflow that runs pytest, a CHANGELOG, the same version in CHANGELOG, /health and /docs,
the bare address that opens /docs, and a git tag for the newest version.
"""
import os
import re
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
WORKFLOWS = ROOT / ".github" / "workflows"


def workflow() -> dict:
    yaml = pytest.importorskip("yaml")
    files = sorted(WORKFLOWS.glob("*.yml")) + sorted(WORKFLOWS.glob("*.yaml"))
    assert files, "make .github/workflows/tests.yml (part A)"
    data = yaml.safe_load(files[0].read_text())
    assert isinstance(data, dict), f"{files[0].name} is not a YAML mapping"
    return data


def steps(data: dict) -> list[dict]:
    jobs = data.get("jobs") or {}
    assert jobs, "the workflow has no jobs:"
    return [step for job in jobs.values() for step in (job.get("steps") or [])]


def changelog_versions() -> list[str]:
    path = ROOT / "CHANGELOG.md"
    assert path.exists(), "make CHANGELOG.md (part C)"
    return re.findall(r"^##\s+v?(\d+\.\d+\.\d+)", path.read_text(), flags=re.M)


# A. Tests on GitHub

def test_workflow_runs_on_push_and_pull_request():
    data = workflow()
    on = data.get("on", data.get(True))          # YAML reads a bare `on` as True
    assert on, "the workflow has no on: section"
    events = on if isinstance(on, (list, str)) else list(on)
    assert "push" in events and "pull_request" in events, f"on: must have push and pull_request, it has {events}"


def test_workflow_installs_and_runs_pytest():
    found = steps(workflow())
    uses = " ".join(str(s.get("uses", "")) for s in found)
    runs = " ".join(str(s.get("run", "")) for s in found)
    assert "actions/checkout" in uses, "the first step must be uses: actions/checkout@v5"
    assert "actions/setup-python" in uses, "add uses: actions/setup-python@v6"
    assert "requirements.txt" in runs, "add a step: run: pip install -r requirements.txt"
    assert "pytest" in runs, "add a step: run: pytest"


def test_workflow_uses_your_python():
    for step in steps(workflow()):
        if "actions/setup-python" in str(step.get("uses", "")):
            given = step.get("with") or {}
            assert given.get("python-version-file") == ".python-version" or str(given.get("python-version", "")).startswith("3.1"), (
                "setup-python needs with: python-version-file: .python-version"
            )
            return
    pytest.fail("no setup-python step")


# C. Versions

def test_changelog_has_two_versions():
    versions = changelog_versions()
    assert len(versions) >= 2, f"CHANGELOG.md needs a ## heading for v1.0.0 and for v1.1.0, found {versions}"
    newest = tuple(map(int, versions[0].split(".")))
    assert newest == max(tuple(map(int, v.split("."))) for v in versions), "the newest version goes at the top"


def test_health_and_docs_show_the_newest_version(client):
    newest = changelog_versions()[0]
    assert client.get("/health").json().get("version") == newest, f'/health must have "version": "{newest}"'
    assert client.get("/openapi.json").json()["info"]["version"] == newest, f"FastAPI(version=...) must be {newest}"


def test_bare_address_opens_docs(client):
    r = client.get("/", follow_redirects=False)
    assert r.status_code in (302, 307), f"GET / must redirect, got {r.status_code}"
    assert r.headers["location"].endswith("/docs")
    assert "/" not in client.get("/openapi.json").json()["paths"], "the / route needs include_in_schema=False"


# D. Releases

def test_tag_for_the_newest_version():
    if not (ROOT / ".git").exists():
        pytest.skip("not a git repository")
    out = subprocess.run(["git", "tag", "--list", "v*"], cwd=ROOT, capture_output=True, text=True, timeout=10)
    tags = out.stdout.split()
    if not tags and os.environ.get("CI"):
        pytest.skip("GitHub Actions checks out without tags")
    newest = changelog_versions()[0]
    assert f"v{newest}" in tags, f"no tag v{newest}: git tag -a v{newest} -m \"...\" and git push origin v{newest}"
