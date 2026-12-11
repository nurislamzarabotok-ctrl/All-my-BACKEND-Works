from fastapi import APIRouter, HTTPException
from sqlalchemy import select

from app.deps import AdminUser, CurrentUser, SessionDep
from app.models import User
from app.schemas import RoleIn, UserIn, UserOut
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def list_users(session: SessionDep, admin: AdminUser):
    return session.scalars(select(User).order_by(User.id)).all()


@router.post("", response_model=UserOut, status_code=201)
def create_user(payload: UserIn, session: SessionDep):
    user = User(
        name=payload.name,
        display_name=payload.display_name or payload.name,
        password_hash=hash_password(payload.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.get("/me", response_model=UserOut)
def read_me(user: CurrentUser):
    return user


@router.patch("/{user_id}/role", response_model=UserOut)
def set_role(user_id: int, payload: RoleIn, session: SessionDep, admin: AdminUser):
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(404, f"User {user_id} not found")
    user.role = payload.role
    session.commit()
    session.refresh(user)
    return user
