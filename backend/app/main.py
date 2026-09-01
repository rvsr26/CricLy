import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.api import auth, teams, matches, analytics, admin, players, series
from app.core.metrics import metrics_middleware
from app.db.session import engine
from app.db.models import Base
from app.redis.client import close_redis
from app.kafka.producer import close_kafka_producer
from app.kafka.consumers import start_all_consumers
from app.services.outbox_publisher import process_outbox_events, stop_outbox_publisher
from app.services.live_fetcher import start_live_fetcher, stop_live_fetcher

# Setup Limiter
limiter = Limiter(key_func=get_remote_address)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up CricPulse AI Backend...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    # Start Outbox Publisher background task
    app.state.outbox_task = asyncio.create_task(process_outbox_events())

    # Start Kafka consumers in background if available
    try:
        app.state.kafka_tasks = await start_all_consumers()
    except Exception as e:
        logger.warning(f"Kafka cluster unavailable: {e} - running in standalone mode.")
    # Start Mock Live Match Fetcher
    app.state.live_fetcher_task = start_live_fetcher()
    logger.info("Backend startup complete.")

    yield

    logger.info("Shutting down CricPulse AI Backend...")
    stop_outbox_publisher()
    stop_live_fetcher()
    if hasattr(app.state, 'outbox_task'):
        app.state.outbox_task.cancel()
    await close_redis()
    await close_kafka_producer()
    if hasattr(app.state, 'kafka_tasks'):
        for task in app.state.kafka_tasks:
            task.cancel()
        await asyncio.gather(*app.state.kafka_tasks, return_exceptions=True)
    logger.info("Shutdown complete.")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Enterprise Real-Time Cricket Analytics Platform",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Metrics Middleware
metrics_middleware(app)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/api/v1")
app.include_router(teams.router, prefix="/api/v1")
app.include_router(matches.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(players.router, prefix="/api/v1")
app.include_router(series.router, prefix="/api/v1")


@app.get("/")
async def root():
    return {"app": settings.APP_NAME, "status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
