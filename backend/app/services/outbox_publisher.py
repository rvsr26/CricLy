import asyncio
import logging
from datetime import datetime, timezone
from sqlalchemy.future import select
from app.db.session import AsyncSessionLocal
from app.db.models import OutboxEvent, OutboxStatus
from app.kafka.producer import send_kafka_event

logger = logging.getLogger(__name__)

_publisher_running = False


async def process_outbox_events():
    """Background task to poll and publish pending outbox events to Kafka."""
    global _publisher_running
    _publisher_running = True
    logger.info("Outbox publisher background service started")

    kafka_offline_warned = False

    while _publisher_running:
        try:
            async with AsyncSessionLocal() as db:
                result = await db.execute(
                    select(OutboxEvent)
                    .where(OutboxEvent.status == OutboxStatus.PENDING)
                    .order_by(OutboxEvent.created_at)
                    .limit(20)
                )
                pending_events = result.scalars().all()

                if pending_events:
                    for event in pending_events:
                        try:
                            await send_kafka_event(
                                topic=event.topic,
                                event=event.payload,
                                key=event.event_key,
                                max_retries=1,
                            )
                            event.status = OutboxStatus.PROCESSED
                            event.processed_at = datetime.now(timezone.utc)
                            logger.debug(f"Outbox event {event.id} published to {event.topic}")
                            kafka_offline_warned = False
                        except Exception as e:
                            if not kafka_offline_warned:
                                logger.info(f"Kafka unavailable for outbox event publishing (running standalone mode): {e}")
                                kafka_offline_warned = True
                            event.retry_count += 1
                            if event.retry_count >= 10:
                                event.status = OutboxStatus.FAILED
                                logger.debug(f"Outbox event {event.id} marked FAILED after max retries")

                    await db.commit()

        except Exception as e:
            logger.debug(f"Outbox publisher loop pause: {e}")

        # Sleep before next polling cycle (longer sleep if offline to preserve CPU)
        poll_interval = 10.0 if kafka_offline_warned else 3.0
        await asyncio.sleep(poll_interval)


def stop_outbox_publisher():
    global _publisher_running
    _publisher_running = False
    logger.info("Outbox publisher background service stopped")
