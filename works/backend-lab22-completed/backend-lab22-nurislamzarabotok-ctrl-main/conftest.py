"""Settings for the test run. You do not need to change this file.

Environment variables win over the .env file, so the tests always get their
own database (test.db, made fresh on every run) and their own key, whatever
is in your .env.
"""
import os
from pathlib import Path

TEST_DB = Path(__file__).resolve().parent / "test.db"
TEST_DB.unlink(missing_ok=True)

os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["SECRET_KEY"] = "pytest-only-secret-key-0123456789abcdef"
