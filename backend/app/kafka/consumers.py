import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer
from app.core.config import settings
from app.redis.client import get_redis_cache

logger = logging.getLogger(__name__)


async def consume_match_events():
    """Consumer for live-match-events — updates Redis state."""
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_MATCH_EVENTS,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="match-state-group",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True,
    )
    await consumer.start()
    logger.info("Match events consumer started")
    try:
        async for msg in consumer:
            event = msg.value
            match_id = event.get("match_id")
            if not match_id:
                continue
            try:
                cache = await get_redis_cache()
                state = await cache.get_match_state(match_id) or {}
                # Update state from event
                if event.get("event_type") == "BALL_DELIVERY":
                    state["score"] = event.get("score_at_ball", state.get("score", 0))
                    state["wickets"] = event.get("wickets_at_ball", state.get("wickets", 0))
                    state["overs"] = event.get("over", state.get("overs", 0.0))
                    state["last_ball"] = _describe_ball(event)
                    await cache.set_match_state(match_id, state)
                    logger.debug(f"Updated Redis state for match {match_id}")
            except Exception as e:
                logger.error(f"Error processing match event: {e}")
    finally:
        await consumer.stop()

# format code in consumers.py with Prettier (2026-05-08 17:22:43 +0530)

# clean up imports in consumers.py (2026-05-08 18:12:03 +0530)
