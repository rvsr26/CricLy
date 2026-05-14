import asyncio
import json
import logging
from typing import Optional
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
from app.core.config import settings

logger = logging.getLogger(__name__)

_producer: Optional[AIOKafkaProducer] = None


async def get_kafka_producer() -> AIOKafkaProducer:
    global _producer
    if _producer is None:
        _producer = AIOKafkaProducer(
            bootstrap_servers=settings.KAFKA_BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            key_serializer=lambda k: k.encode("utf-8") if k else None,
            acks="all",
            enable_idempotence=True,
            max_request_size=1048576,
        )
        await _producer.start()
        logger.info("Kafka producer started")
    return _producer


async def close_kafka_producer():
    global _producer
    if _producer:
        await _producer.stop()
        _producer = None
        logger.info("Kafka producer stopped")


async def send_kafka_event(topic: str, event: dict, key: Optional[str] = None, max_retries: int = 3):
    """Send an event to a Kafka topic with retry logic."""
    last_exception = None
    for attempt in range(max_retries):
        try:
            producer = await get_kafka_producer()
            # Send and wait for delivery report
            metadata = await producer.send_and_wait(topic, value=event, key=key)
            logger.debug(f"Sent event to {topic} [Partition: {metadata.partition}, Offset: {metadata.offset}]")
            return
        except Exception as e:
            last_exception = e
            logger.warning(f"Kafka send attempt {attempt + 1}/{max_retries} failed for {topic}: {e}")
            await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff

    logger.error(f"Failed to send Kafka event to {topic} after {max_retries} attempts: {last_exception}")
    # Here we could implement a dead-letter save to DB
    await log_failed_event(topic, event, str(last_exception))
    raise last_exception


async def log_failed_event(topic: str, event: dict, error: str):
    """Log failed events for manual recovery or background retry."""
    # In a real app, save to a 'failed_events' table in Postgres
    logger.critical(f"DEAD LETTER EVENT: Topic={topic}, Error={error}, Payload={event}")


def build_ball_event_kafka(match_id: str, ball_data: dict) -> dict:
    """Build a standardized ball event for Kafka."""
    return {
        "event_type": "BALL_DELIVERY",
        "match_id": match_id,
        "innings": ball_data.get("innings"),
        "over": ball_data.get("over_ball"),
        "batter": ball_data.get("batter_name"),
        "bowler": ball_data.get("bowler_name"),
        "runs": ball_data.get("runs_off_bat", 0),
        "extras": ball_data.get("extras", 0),
        "total_runs": ball_data.get("total_runs", 0),
        "is_wicket": ball_data.get("is_wicket", False),
        "wicket_type": ball_data.get("wicket_type"),
        "event_subtype": ball_data.get("event_type", "normal"),
        "shot_type": ball_data.get("shot_type"),
        "score_at_ball": ball_data.get("score_at_ball", 0),
        "wickets_at_ball": ball_data.get("wickets_at_ball", 0),
        "timestamp": ball_data.get("timestamp"),
    }

# improve inline documentation in producer.py (2026-05-12 15:26:04 +0530)

# add logs to producer.py (2026-05-14 17:03:23 +0530)

# add logs to producer.py (2026-05-14 17:03:31 +0530)
