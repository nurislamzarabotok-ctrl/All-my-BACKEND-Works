import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError
from sqlalchemy import select

from app.deps import SessionDep
from app.models import Message, Room, User
from app.realtime import manager
from app.schemas import MessageIn
from app.security import read_access_token

router = APIRouter(tags=["websocket"])

HISTORY = 20          # messages a newcomer gets when they join


@router.websocket("/ws/echo")
async def echo(websocket: WebSocket):
    await websocket.accept()                     # the handshake: HTTP becomes a WebSocket
    await websocket.send_text("welcome")
    try:
        while True:
            text = await websocket.receive_text()     # waits here; the loop serves others meanwhile
            if text == "bye":
                await websocket.close(code=1000)      # 1000: a normal close
                return
            if not text.strip():
                await websocket.send_text("empty message")
                continue
            await websocket.send_text(f"echo: {text}")
    except WebSocketDisconnect:                  # the client closed the tab or the connection
        print("echo: the client left")


def user_from_token(session, token: str) -> User | None:
    """The user of a valid token, or None. A browser cannot set an Authorization header on a WebSocket,
    so the token comes in the query string: /ws/rooms/1?token=..."""
    try:
        payload = read_access_token(token)
    except jwt.InvalidTokenError:
        return None
    return session.scalar(select(User).where(User.name == payload["sub"]))


def message_event(message: Message) -> dict:
    return {"type": "message", "room_id": message.room_id, "id": message.id,
            "author": message.author.name, "text": message.text}


@router.websocket("/ws/rooms/{room_id}")
async def room_chat(websocket: WebSocket, room_id: int, session: SessionDep, token: str = ""):
    user = user_from_token(session, token)
    if user is None or session.get(Room, room_id) is None:
        await websocket.close(code=1008)          # 1008: policy violation. Closed before accept
        return

    await manager.connect(room_id, websocket)

    # the last messages, oldest first, to the newcomer only
    stmt = (
        select(Message)
        .where(Message.room_id == room_id)
        .order_by(Message.id.desc())
        .limit(HISTORY)
    )
    last = list(reversed(session.scalars(stmt).all()))
    await websocket.send_json({"type": "history", "room_id": room_id,
                               "messages": [message_event(m) for m in last]})
    await manager.broadcast(room_id, {"type": "join", "room_id": room_id, "user": user.name,
                                      "online": manager.online(room_id)})
    try:
        while True:
            data = await websocket.receive_json()
            try:
                payload = MessageIn.model_validate(data)
            except ValidationError:
                await websocket.send_json({"type": "error", "detail": "text must be 1 to 500 characters"})
                continue
            message = Message(room_id=room_id, author=user, text=payload.text)
            session.add(message)
            session.commit()
            session.refresh(message)
            await manager.broadcast(room_id, message_event(message))
    except WebSocketDisconnect:
        manager.disconnect(room_id, websocket)
        await manager.broadcast(room_id, {"type": "leave", "room_id": room_id, "user": user.name,
                                          "online": manager.online(room_id)})
