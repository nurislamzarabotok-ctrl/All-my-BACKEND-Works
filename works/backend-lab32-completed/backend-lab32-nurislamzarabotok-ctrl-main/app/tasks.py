"""Background jobs that run after the HTTP response is sent."""
from pathlib import Path

from PIL import Image

from app.database import SessionLocal
from app.models import Notification

SMALL = (64, 64)


def small_path(path: Path) -> Path:
    return path.with_name(f"{path.stem}-small{path.suffix}")


def make_thumbnail(path: Path) -> None:
    try:
        with Image.open(path) as image:
            image.thumbnail(SMALL)
            image.save(small_path(path))
    except OSError:
        print(f"thumbnail failed: {path.name}")


def notify(user_id: int, text: str) -> None:
    with SessionLocal() as session:
        session.add(Notification(user_id=user_id, text=text))
        session.commit()
