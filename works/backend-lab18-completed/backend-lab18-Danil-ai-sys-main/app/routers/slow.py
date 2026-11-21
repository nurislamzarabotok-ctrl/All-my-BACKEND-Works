import asyncio
import time
from typing import Annotated

from fastapi import APIRouter, Query

router = APIRouter(prefix="/slow", tags=["slow"])

Seconds = Annotated[float, Query(gt=0, le=3)]


@router.get("/sync")
def slow_sync(seconds: Seconds = 1.0) -> dict:
    # A plain def runs in a worker thread. time.sleep stops only that thread.
    time.sleep(seconds)
    return {"route": "sync", "slept": seconds}


@router.get("/async")
async def slow_async(seconds: Seconds = 1.0) -> dict:
    # An async def runs on the event loop itself. await hands the loop back while we wait.
    await asyncio.sleep(seconds)
    return {"route": "async", "slept": seconds}
