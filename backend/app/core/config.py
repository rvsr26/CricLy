from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CricPulse AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Security
    SECRET_KEY: str = "cricpulse-super-secret-key-change-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://cricpulse:cricpulse123@localhost:5432/cricpulse_db"
    DATABASE_SYNC_URL: str = "postgresql://cricpulse:cricpulse123@localhost:5432/cricpulse_db"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379

    # Kafka
    KAFKA_BOOTSTRAP_SERVERS: str = "localhost:9092"
    KAFKA_TOPIC_MATCH_EVENTS: str = "live-match-events"
    KAFKA_TOPIC_PREDICTION_EVENTS: str = "prediction-events"
    KAFKA_TOPIC_COMMENTARY_EVENTS: str = "commentary-events"
    KAFKA_TOPIC_ANALYTICS_EVENTS: str = "analytics-events"

    # ML Service
    ML_SERVICE_URL: str = "http://localhost:8001"

    # OpenAI
    OPENAI_API_KEY: str = ""

    # CORS
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
    ]

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# clean up imports in config.py (2026-05-07 17:17:35 +0530)
