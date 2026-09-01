import asyncio
import json
import logging
from aiokafka import AIOKafkaConsumer
from app.core.config import settings
from app.redis.client import get_redis_cache
from app.websockets.manager import ws_manager
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


async def consume_match_events():
    """Consumer for live-match-events — updates Redis state."""
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_MATCH_EVENTS,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="match-state-group",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=False,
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

                    # True Event-Driven CQRS: Broadcast to WebSockets *after* Kafka consumption
                    await ws_manager.broadcast_to_match(match_id, {
                        "type": "BALL_UPDATE",
                        "match_id": match_id,
                        "data": state,
                        "ball": {
                            "runs": event.get("runs", 0),
                            "extras": event.get("extras", 0),
                            "is_wicket": event.get("is_wicket", False),
                            "event_type": event.get("event_subtype", "normal"),
                            "over_ball": event.get("over", 0.0),
                            "description": state["last_ball"],
                        },
                        "timestamp": datetime.now(timezone.utc).isoformat(),
                    })

                
                # Manual commit after successful processing
                await consumer.commit()
            except Exception as e:
                logger.error(f"Error processing match event: {e}, sending to Dead Letter Queue")
                # TODO: Implement dead letter queue logic here
    finally:
        await consumer.stop()
        logger.info("Match events consumer stopped")


async def consume_prediction_events():
    """Consumer for prediction-events — stores latest prediction in Redis."""
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_PREDICTION_EVENTS,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="prediction-state-group",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True,
    )
    await consumer.start()
    logger.info("Prediction events consumer started")
    try:
        async for msg in consumer:
            event = msg.value
            match_id = event.get("match_id")
            if not match_id:
                continue
            try:
                cache = await get_redis_cache()
                await cache.set_win_probability(
                    match_id,
                    event.get("team1_win_prob", 0.5),
                    event.get("team2_win_prob", 0.5),
                )
            except Exception as e:
                logger.error(f"Error processing prediction event: {e}")
    finally:
        await consumer.stop()


async def consume_commentary_events():
    """Consumer for commentary-events — logs commentary."""
    consumer = AIOKafkaConsumer(
        settings.KAFKA_TOPIC_COMMENTARY_EVENTS,
        bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
        group_id="commentary-state-group",
        value_deserializer=lambda v: json.loads(v.decode("utf-8")),
        auto_offset_reset="latest",
        enable_auto_commit=True,
    )
    await consumer.start()
    logger.info("Commentary events consumer started")
    try:
        async for msg in consumer:
            event = msg.value
            match_id = event.get("match_id")
            if match_id and event.get("commentary"):
                cache = await get_redis_cache()
                state = await cache.get_match_state(match_id) or {}
                state["last_commentary"] = event["commentary"]
                await cache.set_match_state(match_id, state)
    finally:
        await consumer.stop()


def _describe_ball(event: dict) -> str:
    runs = event.get("runs", 0)
    is_wicket = event.get("is_wicket", False)
    event_subtype = event.get("event_subtype", "normal")

    if is_wicket:
        return "W"
    if event_subtype == "wide":
        return "Wd"
    if event_subtype == "no_ball":
        return f"Nb+{runs}"
    return str(runs)


async def start_all_consumers():
    """Start all consumers as background tasks."""
    tasks = [
        asyncio.create_task(consume_match_events()),
        asyncio.create_task(consume_prediction_events()),
        asyncio.create_task(consume_commentary_events()),
    ]
    logger.info("All Kafka consumers started")
    return tasks
