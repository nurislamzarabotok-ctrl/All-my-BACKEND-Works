"""Runs before the app is imported. You do not need to change this file.

The tests use their own database file, test.db, made fresh each run, their own
secret key, their own upload folder, test_uploads/, fakeredis and the Live Server CORS addresses. Environment variables
beat .env, so your .env is not used.
Once alembic.ini exists, the tables in test.db come from your migrations.
"""
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TEST_DB = ROOT / "test.db"
TEST_DB.unlink(missing_ok=True)
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["SECRET_KEY"] = "pytest-only-secret-key-0123456789abcdef"
TEST_UPLOADS = ROOT / "test_uploads"
shutil.rmtree(TEST_UPLOADS, ignore_errors=True)
os.environ["UPLOAD_DIR"] = str(TEST_UPLOADS)
os.environ["REDIS_URL"] = ""                # fakeredis, even if your .env points to Render
os.environ["CORS_ORIGINS"] = '["http://127.0.0.1:5500", "http://localhost:5500"]'   # the same for everyone, whatever .env says

if (ROOT / "alembic.ini").exists():
    from alembic import command
    from alembic.config import Config

    try:
        command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    except Exception as error:
        raise RuntimeError(f"alembic upgrade head failed on test.db: {type(error).__name__}: {error}") from error
