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
            # kafka_event = build_ball_event_kafka(str(match_id), self._serialize_event(event))
            # await send_kafka_event("match_replay", kafka_event)

            # Delay between balls (default 2 seconds / multiplier)
            delay = 2.0 / speed_multiplier
            await asyncio.sleep(delay)

        self.is_replaying = False
        logger.info(f"Replay completed for match {match_id}")

    def stop_replay(self):
        self.is_replaying = False

    def _serialize_event(self, event: BallEvent) -> dict:
        return {
            "innings": event.innings,
            "over_ball": event.over_ball,
            "runs": event.total_runs,
            "is_wicket": event.is_wicket,
            "event_type": event.event_type.value,
            "score_at_ball": event.score_at_ball,
            "wickets_at_ball": event.wickets_at_ball,
            "timestamp": event.timestamp.isoformat() if event.timestamp else None
        }

# add logs to replay_engine.py (2026-05-12 15:29:25 +0530)

# format code in replay_engine.py with Prettier (2026-05-20 18:14:05 +0530)
