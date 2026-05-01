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
