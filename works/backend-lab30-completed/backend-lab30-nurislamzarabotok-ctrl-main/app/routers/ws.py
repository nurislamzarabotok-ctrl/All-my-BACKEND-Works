import jwt
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import ValidationError
from sqlalchemy import select

from app.deps import SessionDep
from app.models import Bid, Lot, User
from app.realtime import manager
from app.routers.lots import forget
from app.schemas import BidIn
from app.security import read_access_token

router = APIRouter(tags=["websocket"])

HISTORY = 20          # bids a newcomer gets when they join


def user_from_token(session, token: str) -> User | None:
    """The user of a valid token, or None. The token comes in the query string: /ws/lots/1?token=..."""
    try:
        payload = read_access_token(token)
    except jwt.InvalidTokenError:
        return None
    return session.scalar(select(User).where(User.name == payload["sub"]))


def bid_event(bid: Bid) -> dict:
    return {
        "type": "bid",
        "id": bid.id,
        "lot_id": bid.lot_id,
        "author": bid.author,
        "amount": bid.amount,
    }


@router.websocket("/ws/lots/{lot_id}")
async def lot_live(websocket: WebSocket, lot_id: int, session: SessionDep, token: str = ""):
    user = user_from_token(session, token)
    if user is None or session.get(Lot, lot_id) is None:
        await websocket.close(code=1008)          # 1008: policy violation. Closed before accept
        return

    await manager.connect(lot_id, websocket)

    # the last 20 bids, oldest first, to the newcomer only
    stmt = (
        select(Bid)
        .where(Bid.lot_id == lot_id)
        .order_by(Bid.id.desc())
        .limit(HISTORY)
    )
    last = list(reversed(session.scalars(stmt).all()))
    await websocket.send_json({"type": "history", "bids": [bid_event(b) for b in last]})
    await manager.broadcast(lot_id, {"type": "join", "user": user.name, "online": manager.online(lot_id)})
    try:
        while True:
            data = await websocket.receive_json()
            try:
                payload = BidIn.model_validate(data)
            except ValidationError:
                await websocket.send_json({"type": "error", "detail": "amount must be greater than 0"})
                continue
            bid = Bid(lot_id=lot_id, author_user=user, amount=payload.amount)
            session.add(bid)
            session.commit()
            forget(lot_id)
            session.refresh(bid)
            await manager.broadcast(lot_id, bid_event(bid))
    except WebSocketDisconnect:
        manager.disconnect(lot_id, websocket)
        await manager.broadcast(lot_id, {"type": "leave", "user": user.name, "online": manager.online(lot_id)})
