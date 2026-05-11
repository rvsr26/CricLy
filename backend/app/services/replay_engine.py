import asyncio
import logging
from uuid import UUID
from sqlalchemy.future import select
from sqlalchemy.orm import Session
from app.db.models import BallEvent, Match
from app.websockets.manager import manager
from app.kafka.producer import build_ball_event_kafka, send_kafka_event

logger = logging.getLogger(__name__)

class ReplayEngine:
    """
    Engine to replay match events ball-by-ball.
    Useful for 'Time-Travel' debugging and historical match review.
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.is_replaying = False

    async def replay_match(self, match_id: UUID, speed_multiplier: float = 1.0):
        """
        Replay an entire match ball-by-ball.
        """
        self.is_replaying = True
        logger.info(f"Starting replay for match {match_id}")

        # Fetch all events for the match, ordered by timestamp
        query = select(BallEvent).where(BallEvent.match_id == match_id).order_by(BallEvent.timestamp)
        result = await self.db.execute(query)
        events = result.scalars().all()

        if not events:
            logger.warning(f"No events found for match {match_id}")
            self.is_replaying = False
            return

        for i, event in enumerate(events):
            if not self.is_replaying:
                break

            # 1. Broadcast to WebSockets
            payload = {
                "type": "REPLAY_BALL",
                "match_id": str(match_id),
                "event_index": i,
                "total_events": len(events),
                "data": self._serialize_event(event)
            }
            await manager.broadcast_to_match(str(match_id), payload)

            # 2. (Optional) Re-publish to Kafka for analytics reprocessing
