class UserNotFound(Exception):
    def __init__(self, user: int | str) -> None:
        self.user = user


class UserExists(Exception):
    def __init__(self, name: str) -> None:
        self.name = name


class LotNotFound(Exception):
    def __init__(self, lot_id: int) -> None:
        self.lot_id = lot_id


class BadCredentials(Exception):      # one error for "no such user" and "wrong password"
    pass


class InvalidToken(Exception):
    pass


class NotYourLot(Exception):          # the lot exists, but it belongs to someone else
    def __init__(self, lot_id: int) -> None:
        self.lot_id = lot_id
