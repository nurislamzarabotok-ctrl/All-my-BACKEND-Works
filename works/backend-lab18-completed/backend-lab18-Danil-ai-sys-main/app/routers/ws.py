from fastapi import APIRouter, WebSocket, WebSocketDisconnect

router = APIRouter(tags=["websocket"])


@router.websocket("/ws/echo")
async def echo(websocket: WebSocket):
    await websocket.accept()                     # the handshake: HTTP becomes a WebSocket
    await websocket.send_text("welcome")
    try:
        while True:
            text = await websocket.receive_text()     # waits here; the loop serves others meanwhile
            if text == "bye":
                await websocket.close(code=1000)      # 1000: a normal close
                return
            if not text.strip():
                await websocket.send_text("empty message")
                continue
            await websocket.send_text(f"echo: {text}")
    except WebSocketDisconnect:                  # the client closed the tab or the connection
        print("echo: the client left")
