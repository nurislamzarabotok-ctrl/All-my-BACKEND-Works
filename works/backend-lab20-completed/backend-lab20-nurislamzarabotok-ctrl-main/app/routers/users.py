from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.deps import CurrentUser, SessionDep
from app.errors import UserExists
from app.models import User
from app.schemas import UserIn, UserOut
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserOut])
def list_users(session: SessionDep):
    return session.scalars(select(User).order_by(User.id)).all()


@router.post("", response_model=UserOut, status_code=201)
def create_user(payload: UserIn, session: SessionDep):
    user = User(name=payload.name, password_hash=hash_password(payload.password))
    session.add(user)
    try:
        session.commit()
    except IntegrityError:          # UNIQUE constraint failed: users.name
        session.rollback()
        raise UserExists(payload.name)
    session.refresh(user)
    return user


@router.get("/me", response_model=UserOut)
def read_me(user: CurrentUser):
    return user
