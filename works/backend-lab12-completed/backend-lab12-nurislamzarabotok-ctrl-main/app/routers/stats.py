from fastapi import APIRouter
from sqlalchemy import select

from app.deps import SessionDep
from app.models import Message, Room, User

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
def get_stats(session: SessionDep) -> dict:
    messages = session.scalars(select(Message)).all()
    return {
        "users": len(session.scalars(select(User)).all()),
        "rooms": len(session.scalars(select(Room)).all()),
        "messages": len(messages),
        "pinned": sum(m.pinned for m in messages),
    }
