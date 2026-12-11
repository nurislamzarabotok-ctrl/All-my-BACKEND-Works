from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from app.config import settings

password_hash = PasswordHash.recommended()
ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)


def create_access_token(
    sub: str, minutes: int | None = None
) -> str:
    """A signed JWT: who it is (sub) and when it stops working (exp)."""
    ttl = minutes if minutes is not None else settings.access_token_minutes
    exp = datetime.now(timezone.utc) + timedelta(minutes=ttl)
    payload = {"sub": sub, "exp": exp}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def read_access_token(token: str) -> dict:
    """The payload of a valid token. Raises jwt.InvalidTokenError if the signature or exp is wrong."""
    return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
