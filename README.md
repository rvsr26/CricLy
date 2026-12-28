# CricPulse AI

**A Real-Time, Event-Driven Cricket Match Engine**

CricPulse AI is a portfolio project demonstrating event-driven cricket scoring, ball-by-ball events, match replay, and AI-assisted commentary using a modern backend architecture. It is not presented as a production service; see the limitations and model-data notes below.

---

## Architecture Overview

The scoring API persists accepted ball events in PostgreSQL and publishes domain events through the outbox publisher. Kafka consumers update the Redis live-state/read model and fan out updates to connected clients. The ML service is a separate prediction component; see the limitations section for the current model-data caveat.

```mermaid
flowchart LR
    UI[React + TypeScript clients] --> API[FastAPI scoring API]
    API --> PG[(PostgreSQL)]
    API --> OB[Transactional outbox]
    OB --> K[Kafka topics]
    K --> C[Event consumers]
    C --> R[(Redis live read model)]
    R --> WS[WebSocket updates]
    API --> ML[XGBoost prediction service]
    ML --> API
    API --> CM[Async commentary worker]
```

### Tech Stack
- **Frontend**: React, TypeScript, Redux Toolkit, TailwindCSS, Recharts, Vite
- **Backend**: FastAPI (Python), SQLAlchemy (Async)
- **Event Bus**: Apache Kafka (AIOKafka)
- **Databases**:
  - PostgreSQL (Source of Truth / Write Model)
  - Redis (Live State / Read Model & WebSocket Pub/Sub)
- **ML / AI**: XGBoost (Win Probability), OpenAI / LangChain (Automated Commentary)
- **Infrastructure**: Docker Compose, Alembic (Migrations)

---

## Core Features

1. **CQRS & Event-Driven Backbone**: 
   - Write operations (scoring a ball, falling wickets) are validated by FastAPI and committed to PostgreSQL.
   - The ball event is serialized and published to a Kafka topic (`live-match-events`).
   - A Kafka consumer updates the Redis cache, which triggers real-time WebSocket broadcasts to all connected clients.
2. **Time-Travel / Replay**:
   - Matches can be "undone" or replayed sequentially because every ball is stored immutably.
3. **ML Win Predictor**:
   - A dedicated Python ML service trained using XGBoost calculates team win probabilities in real-time based on the current run rate, required run rate, and wickets remaining.
4. **AI Match Commentary**:
   - Asynchronous commentary generation utilizing OpenAI APIs, fully decoupled from the core scoring engine.
5. **Production Hardened**:
   - Docker Multi-stage builds.
   - Idempotent Kafka producers.
   - Strictly version-controlled database migrations via Alembic.

---

## Running the Application

### 1. Prerequisites
- Docker & Docker Compose
- Node.js (for local frontend dev)
- Python 3.10+ (for local backend dev)

### 2. Environment Setup
Copy `.env.example` to `.env` in the root and set a unique `POSTGRES_PASSWORD` and `SECRET_KEY`. Never commit the resulting `.env` file:
```env
OPENAI_API_KEY=your-key
SECRET_KEY=generate-a-secure-random-key
ENVIRONMENT=production
```

### 3. Start with Docker Compose
```bash
docker compose up --build
```

### 4. Access the Platform
- **Frontend**: `http://localhost:5174`
- **Backend API**: `http://localhost:8000/docs`
- **ML Service**: `http://localhost:8001/docs`

---

## Testing

**Backend (Pytest)**
```bash
cd backend
pytest -v
```

**Frontend (Vitest)**
```bash
cd frontend
npm run test
```

---

## Known Limitations

- **OpenTelemetry / Tracing**: Not currently implemented.
- **Enterprise-Grade Global Ordering**: Kafka topics currently guarantee ordering per `match_id` partition key, not globally across the entire cluster.
- **ML Data**: The current ML model (`win_predictor.joblib`) is trained on a synthetic dataset for demonstration purposes. It demonstrates the pipeline but does not reflect real-world predictive accuracy.

---

*Developed as a portfolio project showcasing senior-level engineering practices.*
