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
            if match_id in self._rooms:
                self._rooms[match_id].discard(websocket)
                if not self._rooms[match_id]:
                    del self._rooms[match_id]
        logger.info(f"WebSocket disconnected from match {match_id}")

    async def broadcast_to_match(self, match_id: str, message: dict):
        """Broadcast message to all clients watching a specific match."""
        if match_id not in self._rooms:
            return
        payload = json.dumps(message)
        dead_connections = set()

        async with self._lock:
            connections = set(self._rooms.get(match_id, []))

        for ws in connections:
            try:
                await ws.send_text(payload)
            except Exception:
                dead_connections.add(ws)

        if dead_connections:
            async with self._lock:
                if match_id in self._rooms:
                    self._rooms[match_id] -= dead_connections

    async def broadcast_global(self, message: dict):
        """Broadcast to ALL connected clients (for live scores on home page)."""
        payload = json.dumps(message)
        all_ws = set()
        async with self._lock:
            for ws_set in self._rooms.values():
                all_ws.update(ws_set)
        for ws in all_ws:
            try:
                await ws.send_text(payload)
            except Exception:
                pass

    def _room_size(self, match_id: str) -> int:
        return len(self._rooms.get(match_id, []))

    def get_stats(self) -> dict:
        return {
            "total_connections": sum(len(v) for v in self._rooms.values()),
            "active_rooms": len(self._rooms),
            "rooms": {k: len(v) for k, v in self._rooms.items()},
        }


ws_manager = ConnectionManager()
