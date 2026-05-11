import json
import logging
from typing import Optional
from uuid import UUID
from app.redis.client import get_redis
from app.db.models import Match

logger = logging.getLogger(__name__)

class MatchReadModel:
    """
    CQRS Read Model: Optimized for fast retrieval of live match state.
    Uses Redis as the primary store for read operations.
    """
    
    @staticmethod
    async def update_state(match_id: UUID, state: dict):
        """Update the read model in Redis."""
        redis = await get_redis()
        key = f"match:read:{match_id}"
        await redis.set(key, json.dumps(state))
        logger.debug(f"Updated Read Model for match {match_id}")

    @staticmethod
    async def get_state(match_id: UUID) -> Optional[dict]:
        """Retrieve the current state from the Read Model."""
        redis = await get_redis()
        key = f"match:read:{match_id}"
        data = await redis.get(key)
        if data:
            return json.loads(data)
        return None

    @staticmethod
    def construct_state_from_db(match: Match) -> dict:
        """Helper to build the optimized read state from a DB model."""
        return {
            "id": str(match.id),
            "title": match.title,
            "status": match.status.value,
