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

<!-- lab 27 instructions below -->

---

# Lab 27: Refresh tokens and logout

Two lessons, Tue 01.12: 15:00 to 15:50 and 16:00 to 16:50. Login now gives two tokens: a short access token for every request and a long refresh token that only gets new tokens. The server keeps refresh tokens in a table, so it can close them: on logout, and when a stolen copy comes back.

Before you start, open `refresh.html` from this repository in the browser and go through all the steps with the «Дальше» button.

## 0. Bring your lab 26 code here (5 min)

- [ ] Clone this repository.
- [ ] Copy from your lab 26 folder: `app/`, `docs/`, `migrations/`, `alembic.ini`, `service.py`, `ARCHITECTURE.md`, `requirements.txt`, `pytest.ini`, `.env.example`, `.env`.
- [ ] Do not copy `tests/`, `bench.py`, `conftest.py`, `make_admin.py`, `.git`, `.venv` or `.db` files.
- [ ] Copy the top part of your lab 26 README over the first 3 lines of this one.
- [ ] `git add .`, `git commit -m "Lab 26 code"`, `git push`. Then `git switch -c refresh`.

Lab 26 not finished yet? Copy what you have. Its tests are here too, and its deadline does not change.

## Lesson 1, part A. The table (10 min)

- [ ] In `app/models.py`, add a model. One row is one refresh token that the server gave out:

```python
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    jti: Mapped[str] = mapped_column(primary_key=True)        # the id written inside the token
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    used: Mapped[bool] = mapped_column(default=False)         # True after refresh or logout
```

- [ ] `alembic revision --autogenerate -m "add refresh_tokens"`, then `alembic upgrade head`. A new table needs nothing by hand.

## Lesson 1, part B. Two kinds of token (15 min)

- [ ] In `app/config.py`, change the access time to 15 and add the refresh time:

```python
    access_token_minutes: int = 15        # short: it cannot be taken back
    refresh_token_days: int = 7           # long: kept in the database, can be taken back
```

Put `ACCESS_TOKEN_MINUTES=15` and `REFRESH_TOKEN_DAYS=7` in `.env` and `.env.example` too.

- [ ] In `app/security.py`, replace `create_access_token` and `read_access_token` with these four functions. Each token now says what it is: `"type"`.

```python
def create_access_token(sub: str, minutes: int | None = None) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=minutes or settings.access_token_minutes)
    payload = {"sub": sub, "type": "access", "exp": exp}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def create_refresh_token(sub: str, jti: str) -> str:
    exp = datetime.now(timezone.utc) + timedelta(days=settings.refresh_token_days)
    payload = {"sub": sub, "type": "refresh", "jti": jti, "exp": exp}
    return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)


def read_token(token: str, kind: str) -> dict:
    payload = jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
    if payload.get("type") != kind:
        raise jwt.InvalidTokenError(f"not an {kind} token")
    return payload


def read_access_token(token: str) -> dict:
    return read_token(token, "access")
```

`app/deps.py` does not change: it already calls `read_access_token`, and that now says no to a refresh token. Your WebSocket route gets the same check for free.

> **Зачем `"type"`.** Оба токена подписаны одним ключом. Без `type` refresh-токен на 7 дней подошёл бы и к `GET /users/me`, и вся польза короткого access-токена пропала бы. Тест `test_refresh_token_is_not_an_access_token` проверяет именно это.

## Lesson 1, part C. Login gives a pair (10 min)

- [ ] In `app/schemas.py`, add `refresh_token: str` to `Token`, and a new schema:

```python
class RefreshIn(BaseModel):
    refresh_token: str
```

- [ ] In `app/routers/auth.py`, add a helper and use it at the end of `login`:

```python
from uuid import uuid4


def new_pair(session, user: User) -> Token:
    """A new access token and a new refresh token. The refresh token gets its own row."""
    jti = uuid4().hex
    session.add(RefreshToken(jti=jti, user_id=user.id))
    session.commit()
    return Token(
        access_token=create_access_token(user.name),
        refresh_token=create_refresh_token(user.name, jti),
        token_type="bearer",
    )
```

```python
    return new_pair(session, user)          # the last line of login
```

- [ ] `pytest tests/test_11_refresh.py -k "two_tokens or have_a_type or short or stored or not_an_access or still_works"`: 6 passed

> **Что такое `jti`.** «JWT ID», стандартное имя для номера токена. Внутри refresh-токена лежит `jti`, в таблице лежит строка с тем же `jti`. По нему сервер находит строку и смотрит, не закрыт ли токен. Сам токен в базе не хранится, только его номер.

## Lesson 1, part D. `POST /auth/refresh` (10 min)

- [ ] In `app/routers/auth.py`:

```python
def find_refresh_token(session, token: str) -> RefreshToken:
    try:
        payload = read_token(token, "refresh")
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Invalid refresh token")
    stored = session.get(RefreshToken, payload.get("jti", ""))
    if stored is None:
        raise HTTPException(401, "Invalid refresh token")
    return stored


@router.post("/refresh", response_model=Token)
def refresh(payload: RefreshIn, session: SessionDep):
    stored = find_refresh_token(session, payload.refresh_token)
    stored.used = True
    return new_pair(session, session.get(User, stored.user_id))       # commits both rows
```

Imports you need: `import jwt`, `RefreshToken` from `app.models`, `RefreshIn` from `app.schemas`, `create_refresh_token` and `read_token` from `app.security`.

- [ ] `pytest tests/test_11_refresh.py -k "new_pair or cannot_refresh or broken_refresh or without_body"`: 4 passed

> **Почему refresh отдаёт новый refresh-токен.** Это называется ротация: каждый refresh-токен работает один раз. Старый помечается `used = True`, клиент получает новую пару. Так у каждого токена короткая жизнь, даже если пользователь сидит в приложении неделю.

## Lesson 2, part E. A used token comes back (15 min)

`refresh` marks the token used, but it never checks `used`. Try it in `/docs`: the same refresh token works again and again.

- [ ] Add the check at the top of `refresh`, right after `find_refresh_token`:

```python
    if stored.used:
        # A used token came back: someone has a copy. Close every refresh token of this user.
        for token in session.scalars(select(RefreshToken).where(RefreshToken.user_id == stored.user_id)):
            token.used = True
        session.commit()
        raise HTTPException(401, "Refresh token reused, log in again")
```

- [ ] `pytest tests/test_11_refresh.py -k "works_once or reuse"`: 2 passed

> **Почему закрываются все токены.** Сервер не знает, кто прислал старый токен: вор или сам пользователь. Зато он точно знает, что копий две. Поэтому он закрывает всё, и обоим придётся войти заново. Настоящий пользователь знает пароль и войдёт. Вор пароля не знает.

## Lesson 2, part F. Logout (10 min)

- [ ] One more route in `app/routers/auth.py`:

```python
@router.post("/logout", status_code=204)
def logout(payload: RefreshIn, session: SessionDep) -> None:
    stored = find_refresh_token(session, payload.refresh_token)
    stored.used = True
    session.commit()
```

- [ ] `pytest tests/test_11_refresh.py`: 14 passed

> **Что logout не может.** Access-токен после logout ещё работает, пока не истечёт его `exp`. Сервер не хранит access-токены и не может их закрыть. Поэтому access живёт 15 минут, а не неделю: это самое долгое, что украденный access-токен может прожить.

## Hand in by 16:50 (10 min)

- [ ] Go through the table in `REPORT.md` in `/docs`
- [ ] `pytest`: everything passes
- [ ] Commit, push, open a PR from `refresh`, read your own **Files changed**, merge
- [ ] `REPORT.md` filled in, committed to `main`

Deadline: Thu 03.12, 23:59.
