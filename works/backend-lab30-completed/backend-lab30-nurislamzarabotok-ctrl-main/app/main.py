import os
import time
from pathlib import Path
from uuid import uuid4

import redis
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.exc import IntegrityError

from app.cache import cache
from app.config import settings
from app.errors import BadCredentials, InvalidToken, LotNotFound, NotYourLot, UserNotFound
from app.logs import log, request_id, setup_logging
from app.routers import auth, lots, users, ws

setup_logging(settings.log_level)

DESCRIPTION = """
Live auction: users open lots, others place bids, and everyone watching a lot sees new bids at once.

**How to start:** `POST /api/v1/users` to sign up, then click **Authorize** (or call `POST /api/v1/auth/token`).
Access tokens live 15 minutes; get a new pair with `POST /api/v1/auth/refresh`.

Live bids: WebSocket `/api/v1/ws/lots/{lot_id}?token=<access token>`.
"""

TAGS = [
    {"name": "users", "description": "Sign up, profile, password, avatar and notifications. Admins see all users."},
    {"name": "auth", "description": "Log in, rotate refresh tokens, and log out."},
    {"name": "lots", "description": "Auction lots and bids on them. Only the owner may edit a lot."},
    {"name": "health", "description": "Server health check."},
]

VERSION = "1.1.0"

app = FastAPI(
    title=settings.app_name,
    version=VERSION,
    description=DESCRIPTION,
    openapi_tags=TAGS,
)

API = "/api/v1"
for router in (users.router, auth.router, lots.router, ws.router):
    app.include_router(router, prefix=API)
    app.include_router(router, include_in_schema=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

WEB = Path(__file__).resolve().parent.parent / "web"
app.mount("/web", StaticFiles(directory=WEB, html=True), name="web")


@app.middleware("http")
async def log_requests(request: Request, call_next):
    rid = request.headers.get("X-Request-ID", "")
    if not rid or len(rid) > 64:
        rid = uuid4().hex
    request_id.set(rid)
    start = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        log.exception("unhandled error in %s %s", request.method, request.url.path)
        response = JSONResponse(
            status_code=500,
            content={"detail": "Internal server error", "request_id": rid},
        )
    ms = round((time.perf_counter() - start) * 1000)
    log.info("%s %s %s %d ms", request.method, request.url.path, response.status_code, ms)
    response.headers["X-Request-ID"] = rid
    return response


@app.get("/", include_in_schema=False)
def root():
    """Redirect the bare address to Swagger UI docs."""
    return RedirectResponse("/docs")


@app.get("/health", tags=["health"])
def health() -> dict:
    """Returns 200 while the server runs, with version, Redis status, and git commit."""
    try:
        cache.ping()
        redis_state = "ok"
    except redis.RedisError:
        redis_state = "down"
    return {
        "status": "ok",
        "version": VERSION,
        "redis": redis_state,
        "commit": os.environ.get("RENDER_GIT_COMMIT", "local")[:7],
    }


@app.exception_handler(IntegrityError)
async def integrity_error(request: Request, exc: IntegrityError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": "Conflict with existing data"})


@app.exception_handler(UserNotFound)
def user_not_found(request: Request, exc: UserNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": f"User {exc.user} not found", "code": "user_not_found"},
    )


@app.exception_handler(LotNotFound)
def lot_not_found(request: Request, exc: LotNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": f"Lot {exc.lot_id} not found", "code": "lot_not_found"},
    )


@app.exception_handler(BadCredentials)
def bad_credentials(request: Request, exc: BadCredentials) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"detail": "Incorrect username or password", "code": "bad_credentials"},
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(InvalidToken)
def invalid_token(request: Request, exc: InvalidToken) -> JSONResponse:
    return JSONResponse(
        status_code=401,
        content={"detail": "Invalid or expired token", "code": "invalid_token"},
        headers={"WWW-Authenticate": "Bearer"},
    )


@app.exception_handler(NotYourLot)
def not_your_lot(request: Request, exc: NotYourLot) -> JSONResponse:
    return JSONResponse(
        status_code=403,
        content={"detail": f"Lot {exc.lot_id} belongs to another user", "code": "not_your_lot"},
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app)
