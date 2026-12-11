from typing import Annotated
from uuid import uuid4

import jwt
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.deps import SessionDep
from app.errors import BadCredentials
from app.models import RefreshToken, User
from app.schemas import RefreshIn, Token
from app.security import create_access_token, create_refresh_token, read_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


def authenticate_user(session, name: str, password: str) -> User | None:
    user = session.scalar(select(User).where(User.name == name))
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user


def new_pair(session, user: User) -> Token:
    jti = uuid4().hex
    session.add(RefreshToken(jti=jti, user_id=user.id))
    session.commit()
    return Token(
        access_token=create_access_token(user.name),
        refresh_token=create_refresh_token(user.name, jti),
        token_type="bearer",
    )


def find_refresh_token(session, token: str) -> RefreshToken:
    try:
        payload = read_token(token, "refresh")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid refresh token")
    stored = session.get(RefreshToken, payload.get("jti", ""))
    if stored is None:
        raise HTTPException(401, "Invalid refresh token")
    return stored


@router.post("/token", response_model=Token)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
):
    user = authenticate_user(session, form.username, form.password)
    if user is None:
        raise BadCredentials()
    return new_pair(session, user)


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshIn, session: SessionDep):
    stored = find_refresh_token(session, payload.refresh_token)
    if stored.used:
        for token in session.scalars(select(RefreshToken).where(RefreshToken.user_id == stored.user_id)):
            token.used = True
        session.commit()
        raise HTTPException(401, "Refresh token reused, log in again")
    stored.used = True
    return new_pair(session, session.get(User, stored.user_id))


@router.post("/logout", status_code=204)
def logout(payload: RefreshIn, session: SessionDep) -> None:
    stored = find_refresh_token(session, payload.refresh_token)
    stored.used = True
    session.commit()
