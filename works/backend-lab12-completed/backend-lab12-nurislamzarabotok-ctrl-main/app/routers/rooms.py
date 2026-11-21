from fastapi import APIRouter
from sqlalchemy import select

from app.deps import SessionDep
from app.errors import RoomNotFound
from app.models import Room
from app.schemas import RoomIn, RoomOut

router = APIRouter(prefix="/rooms", tags=["rooms"])


@router.get("", response_model=list[RoomOut])
def list_rooms(session: SessionDep):
    return session.scalars(select(Room).order_by(Room.id)).all()


@router.post("", response_model=RoomOut, status_code=201)
def create_room(payload: RoomIn, session: SessionDep):
    room = Room(title=payload.title)
    session.add(room)
    session.commit()
    session.refresh(room)
    return room


@router.get("/{room_id}", response_model=RoomOut)
def get_room(room_id: int, session: SessionDep):
    room = session.get(Room, room_id)
    if room is None:
        raise RoomNotFound(room_id)
    return room
