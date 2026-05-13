import asyncio
import json
import logging
from typing import Dict, Set
from fastapi import WebSocket, WebSocketDisconnect

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections grouped by match room."""

    def __init__(self):
        # match_id -> set of connected websockets
        self._rooms: Dict[str, Set[WebSocket]] = {}
        self._lock = asyncio.Lock()

    async def connect(self, match_id: str, websocket: WebSocket):
        await websocket.accept()
        async with self._lock:
            if match_id not in self._rooms:
                self._rooms[match_id] = set()
            self._rooms[match_id].add(websocket)
        logger.info(f"WebSocket connected to match {match_id}. Total: {self._room_size(match_id)}")

    async def disconnect(self, match_id: str, websocket: WebSocket):
        async with self._lock:
