from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import model_validator
from typing import List
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "CricPulse AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # Security
    SECRET_KEY: str = "unsafe-default-secret-key"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./cricpulse.db")
    DATABASE_SYNC_URL: str = os.getenv("DATABASE_SYNC_URL", "sqlite:///./cricpulse.db")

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

    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:5174",
        "http://127.0.0.1:5174",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 60

    JWT_ALGORITHM: str = "HS256"
    LOG_LEVEL: str = "info"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        extra="ignore"
    )

    @model_validator(mode='after')
    def validate_secrets(self) -> 'Settings':
        if self.ENVIRONMENT.lower() == "production" and self.SECRET_KEY == "unsafe-default-secret-key":
            raise ValueError("FATAL: SECRET_KEY must be securely set in production environment!")
        return self


settings = Settings()
