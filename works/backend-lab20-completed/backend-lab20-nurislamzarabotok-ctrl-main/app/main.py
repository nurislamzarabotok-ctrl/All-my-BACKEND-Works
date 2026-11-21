from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.database import Base, engine
from app.errors import BadCredentials, InvalidToken, LotNotFound, NotYourLot, UserExists, UserNotFound
from app.routers import auth, lots, users, ws

Base.metadata.create_all(engine)      # CREATE TABLE for every model, if the table is not there yet

app = FastAPI(title="Live Auction API")

app.include_router(users.router)
app.include_router(auth.router)
app.include_router(lots.router)
app.include_router(ws.router)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.exception_handler(UserNotFound)
def user_not_found(request: Request, exc: UserNotFound) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"detail": f"User {exc.user} not found", "code": "user_not_found"},
    )


@app.exception_handler(UserExists)
def user_exists(request: Request, exc: UserExists) -> JSONResponse:
    return JSONResponse(
        status_code=409,
        content={"detail": f"The name {exc.name} is taken", "code": "user_exists"},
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
