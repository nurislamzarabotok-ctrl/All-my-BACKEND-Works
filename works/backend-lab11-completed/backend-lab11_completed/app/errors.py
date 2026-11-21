class UserNotFound(Exception):
    def __init__(self, user_id: int) -> None:
        self.user_id = user_id


class UserExists(Exception):
    def __init__(self, name: str) -> None:
        self.name = name


class RoomNotFound(Exception):
    def __init__(self, room_id: int) -> None:
        self.room_id = room_id
