# 🏏 CricPulse AI — Enterprise Cricket Analytics Platform

CricPulse AI is a high-performance, real-time cricket analytics platform featuring live scoring, machine learning-based win predictions, AI-driven commentary, and advanced data visualizations.

Built for **scalability, resilience, and premium user experience**.

---

## 🏗 System Architecture

```mermaid
graph TD
    User((User/Browser))
    Gateway[Nginx Gateway]
    Frontend[React + TS SPA]
    Backend[FastAPI API Gateway]
    Redis[(Redis - Live State)]
    Postgres[(Postgres - Source of Truth)]
    Kafka{Apache Kafka}
    ML[ML Service - XGBoost]
    AI[AI Engine - LangChain]
    
    User <--> Gateway
    Gateway --> Frontend
    Gateway <--> Backend
    Backend <--> Redis
    Backend <--> Postgres
    Backend --> Kafka
    Kafka --> ML
    Kafka --> AI
    ML --> Redis
    AI --> Redis
    Backend <--> ML
```

## 🚀 Key Features

### 1. **Elite Engineering**
- **Event-Driven Architecture**: Uses Apache Kafka for high-throughput event processing.
- **CQRS Pattern**: Separated Read/Write models using Redis and PostgreSQL.
- **Event Replay Engine**: Reconstruct match states from Kafka logs for time-travel debugging.
- **Distributed Tracing**: OpenTelemetry integration for tracing events across microservices.

### 2. **Real-time & AI**
- **Live Match Center**: Sub-second updates via WebSockets.
- **XGBoost Win Predictor**: Real-time win probability calculation.
- **AI Match Narrative**: Contextual match commentary generated via GPT-4.

### 3. **Premium UX**
- **Glassmorphic UI**: Modern dark theme with smooth Framer Motion animations.
- **Command Palette**: `Ctrl + K` interface for ultra-fast navigation.
- **Time-Travel Slider**: Revisit any moment of the match with instant state reconstruction.
- **Official Scoring Panel**: Professional interface with keyboard shortcuts (`0-6`, `W`, `U`).

---

## 🛠 Tech Stack

- **Frontend**: React 18, TypeScript, Tailwind CSS, Redux Toolkit, Framer Motion, Recharts.
- **Backend**: FastAPI, SQLAlchemy (Async), Alembic, Pydantic.
- **Data**: PostgreSQL 15, Redis 7, Apache Kafka (Confluent).
- **AI/ML**: XGBoost, Scikit-learn, LangChain, OpenAI.
- **DevOps**: Docker, Docker Compose, Nginx, Prometheus, Grafana, k6.

---

## 🏁 Quick Start

### 1. Launch Services
```bash
docker-compose up --build
```

### 2. Seed Enterprise Data
```bash
docker-compose exec backend python scripts/seed_data.py
```

### 3. Run Load Tests
```bash
k6 run scripts/load_test.js
```

---

## 🔐 Security & Reliability
- **Security Headers**: Nginx configured with CSP, X-Frame-Options, and HSTS.
- **Kafka Resilience**: Idempotent producers with exponential backoff retries.
- **Database Optimization**: Indexed on critical fields (`match_id`, `player_id`, `timestamp`).

---

Built with ❤️ for High-Performance Sports Tech.

<!-- Documentation updated at 2026-05-04 11:49:01 +0530 -->

<!-- Documentation updated at 2026-05-04 13:47:53 +0530 -->
