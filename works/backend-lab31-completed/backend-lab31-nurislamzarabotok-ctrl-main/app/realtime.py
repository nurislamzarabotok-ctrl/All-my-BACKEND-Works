from fastapi import WebSocket


class ConnectionManager:
    """Who is connected to which lot room, and how to send one event to all of them."""

    def __init__(self) -> None:
        self.rooms: dict[int, set[WebSocket]] = {}      # lot id -> the open connections in it

    async def connect(self, lot_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(lot_id, set()).add(websocket)

    def disconnect(self, lot_id: int, websocket: WebSocket) -> None:
        room = self.rooms.get(lot_id)
        if room is not None:
            room.discard(websocket)
            if not room:
                self.rooms.pop(lot_id, None)

    async def broadcast(self, lot_id: int, event: dict) -> None:
        for websocket in list(self.rooms.get(lot_id, set())):
            await websocket.send_json(event)

    def online(self, lot_id: int) -> int:
        return len(self.rooms.get(lot_id, set()))


manager = ConnectionManager()
