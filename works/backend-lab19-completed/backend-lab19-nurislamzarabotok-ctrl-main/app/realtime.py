from fastapi import WebSocket


class ConnectionManager:
    """Who is connected to which room, and how to send one event to all of them."""

    def __init__(self) -> None:
        self.rooms: dict[int, set[WebSocket]] = {}      # room id -> the open connections in it

    async def connect(self, room_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.rooms.setdefault(room_id, set()).add(websocket)

    def disconnect(self, room_id: int, websocket: WebSocket) -> None:
        room = self.rooms.get(room_id)
        if room is not None:
            room.discard(websocket)
            if not room:
                self.rooms.pop(room_id, None)

    async def broadcast(self, room_id: int, event: dict) -> None:
        for websocket in list(self.rooms.get(room_id, set())):
            await websocket.send_json(event)

    def online(self, room_id: int) -> int:
        return len(self.rooms.get(room_id, set()))


manager = ConnectionManager()
