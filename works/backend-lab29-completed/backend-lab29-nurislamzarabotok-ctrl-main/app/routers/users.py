from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, BackgroundTasks, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy import delete, select

from app.config import settings
from app.deps import AdminUser, CurrentUser, SessionDep
from app.models import Notification, RefreshToken, User
from app.schemas import NotificationOut, PasswordIn, ProfilePatch, RoleIn, UserIn, UserOut
from app.security import hash_password, verify_password
from app.tasks import make_thumbnail, small_path

router = APIRouter(prefix="/users", tags=["users"])

KINDS = {b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg"}


def avatar_dir() -> Path:
    folder = Path(settings.upload_dir) / "avatars"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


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


@router.patch("/me", response_model=UserOut)
def change_me(payload: ProfilePatch, session: SessionDep, user: CurrentUser):
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    session.commit()
    session.refresh(user)
    return user


@router.post("/me/password", status_code=204)
def change_password(payload: PasswordIn, session: SessionDep, user: CurrentUser) -> None:
    if not verify_password(payload.old_password, user.password_hash):
        raise HTTPException(403, "Old password is wrong")
    user.password_hash = hash_password(payload.new_password)
    session.execute(delete(RefreshToken).where(RefreshToken.user_id == user.id))
    session.commit()


@router.post("/me/avatar", response_model=UserOut)
def upload_avatar(file: UploadFile, session: SessionDep, user: CurrentUser, tasks: BackgroundTasks):
    data = file.file.read(settings.avatar_max_bytes + 1)
    if len(data) > settings.avatar_max_bytes:
        raise HTTPException(413, f"File is larger than {settings.avatar_max_bytes} bytes")
    ext = next((ext for start, ext in KINDS.items() if data.startswith(start)), None)
    if ext is None:
        raise HTTPException(415, "Only PNG or JPEG images")

    name = uuid4().hex + ext
    (avatar_dir() / name).write_bytes(data)
    if user.avatar:
        (avatar_dir() / user.avatar).unlink(missing_ok=True)
        small_path(avatar_dir() / user.avatar).unlink(missing_ok=True)
    user.avatar = name
    tasks.add_task(make_thumbnail, avatar_dir() / name)
    session.commit()
    session.refresh(user)
    return user


@router.get("/me/notifications", response_model=list[NotificationOut])
def my_notifications(session: SessionDep, user: CurrentUser):
    stmt = select(Notification).where(Notification.user_id == user.id).order_by(Notification.id.desc())
    return session.scalars(stmt).all()


@router.get("/{user_id}/avatar")
def get_avatar(
    user_id: int,
    session: SessionDep,
    viewer: CurrentUser,
    size: Literal["full", "small"] = "full",
):
    owner = session.get(User, user_id)
    if owner is None or not owner.avatar:
        raise HTTPException(404, "No avatar")
    path = avatar_dir() / owner.avatar
    if size == "small" and small_path(path).exists():
        path = small_path(path)
    return FileResponse(path)


@router.patch("/{user_id}/role", response_model=UserOut)
def set_role(user_id: int, payload: RoleIn, session: SessionDep, admin: AdminUser):
    user = session.get(User, user_id)
    if user is None:
        raise HTTPException(404, f"User {user_id} not found")
    user.role = payload.role
    session.commit()
    session.refresh(user)
    return user
