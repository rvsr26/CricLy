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
