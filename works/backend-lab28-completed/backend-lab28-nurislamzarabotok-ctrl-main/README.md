# Live Auction API

An auction API where users create lots, place bids, and watch new bids arrive live over WebSockets.

## How to run

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
alembic upgrade head
fastapi dev app/main.py
```

Run tests:

```bash
pytest
```

<!-- lab 28 instructions below -->

---

# Lab 28: Profile, password and avatar

Homework. Deadline: **Tue 08.12, 23:59**. Lab 29 has the same deadline, so start with this one.

Users can now change their own profile, change their password, and upload a picture. The server checks the size and the type of every file and picks the file name itself.

## 0. Bring your lab 27 code here (5 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 27 folder: `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.gitignore`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of your lab 27 README over the first 3 lines of this one.
- [ ] `git add .`, `git commit -m "Lab 27 code"`, `git push`. Then `git switch -c profile`.

Lab 27 not finished yet? Copy what you have. Its tests are here too.

## Part A. Bio and PATCH /users/me (20 min)

- [ ] In `app/models.py`, add two columns and a property to `User`:

```python
    bio: Mapped[str | None]
    avatar: Mapped[str | None]          # the file name in uploads/avatars, made by the server

    @property
    def avatar_url(self) -> str | None:
        return f"/users/{self.id}/avatar" if self.avatar else None
```

- [ ] `alembic revision --autogenerate -m "add bio and avatar"`, then `alembic upgrade head`. Both columns may be empty (`str | None`), so old rows are fine and one step is enough.

- [ ] In `app/schemas.py`, add two lines at the end of `UserOut`, and two new schemas:

```python
class UserOut(BaseModel):
    ...
    bio: str | None = None
    avatar_url: str | None = None


class ProfilePatch(BaseModel):
    model_config = ConfigDict(extra="forbid")       # name, role and password cannot change here

    display_name: Annotated[str, Field(min_length=1, max_length=64)] | None = None
    bio: Annotated[str, Field(max_length=200)] | None = None


class PasswordIn(BaseModel):
    old_password: str
    new_password: Annotated[str, Field(min_length=8, max_length=128)]
```

- [ ] In `app/routers/users.py`, right after `read_me`:

```python
@router.patch("/me", response_model=UserOut)
def change_me(payload: ProfilePatch, session: SessionDep, user: CurrentUser):
    for field, value in payload.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    session.commit()
    session.refresh(user)
    return user
```

- [ ] `pytest tests/test_12_profile.py -k "patch or bio"`: 8 passed

> **Почему `/users/me`, а не `/users/{id}`.** Пользователя берём из токена, а не из адреса. Чужой id в адрес не подставить, поэтому проверка «это мой профиль?» не нужна вообще.
>
> **`exclude_none=True`.** Меняем только то, что прислали. `{"bio": "..."}` не трогает `display_name`. Чтобы стереть bio, присылают пустую строку `""`.

## Part B. Change the password (20 min)

- [ ] In `app/routers/users.py`:

```python
@router.post("/me/password", status_code=204)
def change_password(payload: PasswordIn, session: SessionDep, user: CurrentUser) -> None:
    if not verify_password(payload.old_password, user.password_hash):
        raise HTTPException(403, "Old password is wrong")
    user.password_hash = hash_password(payload.new_password)
    # Every device logged in with the old password must log in again.
    session.execute(delete(RefreshToken).where(RefreshToken.user_id == user.id))
    session.commit()
```

Imports: `delete` from `sqlalchemy`, `RefreshToken` from `app.models`, `PasswordIn` and `ProfilePatch` from `app.schemas`, `verify_password` from `app.security`.

- [ ] `pytest tests/test_12_profile.py -k "change_password or old_password or new_password or closes"`: 4 passed

> **Зачем старый пароль, если токен уже есть.** Токен могли украсть, или телефон остался открытым на столе. Со старым паролем чужой человек не сменит пароль и не отберёт аккаунт.
>
> **Почему удаляем refresh-токены.** Пароль меняют, когда боятся, что его знает кто-то ещё. Значит, и все входы со старым паролем надо закрыть. Строки удаляются, поэтому старый refresh-токен получает обычный 401 «Invalid refresh token».

## Part C. Upload an avatar (30 min)

- [ ] In `app/config.py`, two new settings (and the same two lines in `.env.example`: `UPLOAD_DIR=uploads`, `AVATAR_MAX_BYTES=1000000`):

```python
    upload_dir: str = "uploads"           # files from users go here, never into the code folders
    avatar_max_bytes: int = 1_000_000     # 1 MB
```

- [ ] In `.gitignore`, check that `uploads/` and `test_uploads/` are there. Files from users never go to GitHub.

- [ ] At the top of `app/routers/users.py`:

```python
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from fastapi.responses import FileResponse

from app.config import settings

# The first bytes of a file say what it really is. The name and content_type are only what the client says.
KINDS = {b"\x89PNG\r\n\x1a\n": ".png", b"\xff\xd8\xff": ".jpg"}


def avatar_dir() -> Path:
    folder = Path(settings.upload_dir) / "avatars"
    folder.mkdir(parents=True, exist_ok=True)
    return folder
```

- [ ] The route:

```python
@router.post("/me/avatar", response_model=UserOut)
def upload_avatar(file: UploadFile, session: SessionDep, user: CurrentUser):
    data = file.file.read(settings.avatar_max_bytes + 1)      # one byte more than allowed is enough to know
    if len(data) > settings.avatar_max_bytes:
        raise HTTPException(413, f"File is larger than {settings.avatar_max_bytes} bytes")
    ext = next((ext for start, ext in KINDS.items() if data.startswith(start)), None)
    if ext is None:
        raise HTTPException(415, "Only PNG or JPEG images")

    name = uuid4().hex + ext                 # our name, never the client's file.filename
    (avatar_dir() / name).write_bytes(data)
    if user.avatar:
        (avatar_dir() / user.avatar).unlink(missing_ok=True)
    user.avatar = name
    session.commit()
    session.refresh(user)
    return user
```

- [ ] `pytest tests/test_12_profile.py -k "upload or 413 or 415 or trusted or file_name"`: 8 passed

> **Почему не верим `content_type` и имени файла.** Их пишет клиент. Переименуйте `virus.exe` в `cat.png`, и браузер честно отправит `image/png`. Первые байты файла подделать сложнее: у каждого PNG они одни и те же (`89 50 4E 47`), у JPEG тоже (`FF D8 FF`).
>
> **Почему имя придумывает сервер.** Имя с `..` вывело бы файл из папки `uploads/avatars` и записало его поверх вашего кода, например в `app/main.py`. Имя `uuid4().hex` всегда новое и без папок.
>
> **413 и 415.** 413 Content Too Large: файл больше лимита. 415 Unsupported Media Type: тип не тот. Читаем не весь файл, а лимит плюс один байт: если прочитался лишний байт, файл уже слишком большой.

## Part D. Give the avatar back (15 min)

- [ ] In `app/routers/users.py`:

```python
@router.get("/{user_id}/avatar")
def get_avatar(user_id: int, session: SessionDep, viewer: CurrentUser):
    owner = session.get(User, user_id)
    if owner is None or not owner.avatar:
        raise HTTPException(404, "No avatar")
    return FileResponse(avatar_dir() / owner.avatar)
```

- [ ] `pytest tests/test_12_profile.py`: 25 passed
- [ ] `pytest`: everything passes

> **Зачем `viewer: CurrentUser`, если он не используется.** Это проверка доступа: без токена 401. Аватары видят только те, кто вошёл в систему, а не весь интернет.

## Try it in /docs (10 min)

- [ ] `fastapi dev app/main.py`, open `/docs`, log in with the Authorize button.
- [ ] `POST /users/me/avatar`: Swagger shows a «Choose File» button. Upload any PNG or JPEG photo under 1 MB.
- [ ] Open the `avatar_url` from the answer in Bruno with your token (Auth, Bearer Token). Bruno shows the picture.
- [ ] Look into `uploads/avatars/`: what is the file called?

## Hand in by Tue 08.12, 23:59

- [ ] `REPORT.md` filled in
- [ ] `pytest`: everything passes
- [ ] Commit, push, open a PR from `profile`, read your own **Files changed**, merge
