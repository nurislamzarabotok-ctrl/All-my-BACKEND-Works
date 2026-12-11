from typing import Annotated
from uuid import uuid4

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.deps import SessionDep
from app.limits import login_limiter
from app.models import RefreshToken, User
from app.schemas import RefreshIn, Token
from app.security import create_access_token, create_refresh_token, read_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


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
    request: Request,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: SessionDep,
):
    host = request.client.host if request.client else "unknown"
    key = f"{host}:{form.username}"
    wait = login_limiter.wait(key)
    if wait:
        raise HTTPException(
            429,
            f"Too many failed logins, try again in {wait} s",
            headers={"Retry-After": str(wait)},
        )
    user = session.scalar(select(User).where(User.name == form.username))
    if user is None or not verify_password(form.password, user.password_hash):
        login_limiter.hit(key)
        raise HTTPException(
            401,
            "Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    login_limiter.reset(key)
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
