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
            "score": {
                "inn1": {"runs": match.inn1_score, "wickets": match.inn1_wickets, "overs": match.inn1_overs},
                "inn2": {"runs": match.inn2_score, "wickets": match.inn2_wickets, "overs": match.inn2_overs},
            },
            "current_innings": match.current_innings,
            "last_updated": match.updated_at.isoformat() if match.updated_at else None
        }

# Command Handlers (Conceptual)
async def handle_score_update_command(match_id: UUID, new_score_data: dict):
    """
    Example of a CQRS Command Handler.
    1. Updates Postgres (Write Model)
    2. Invalidates/Updates Redis (Read Model)
    3. Triggers WebSockets/Kafka
    """
    # Logic moved here from services/match_service.py in a full CQRS refactor
    pass

# clean up imports in cqrs_logic.py (2026-05-13 18:49:02 +0530)
