# CricPulse AI – Interview Cheat Sheet

## 1. Project Elevator Pitches

**30 Seconds**
"CricPulse AI is a real-time cricket scoring and analytics engine. I built it using React and FastAPI, leveraging an event-driven architecture with Kafka to process ball-by-ball updates. It uses CQRS with PostgreSQL as the source of truth and Redis for high-speed WebSocket broadcasts, all backed by an XGBoost ML service for live win-probability."

**60 Seconds**
"I architected CricPulse AI as a production-grade, event-driven platform capable of handling real-time cricket matches. The backend uses FastAPI and async SQLAlchemy with PostgreSQL for persistent scoring data. Every delivery triggers a Kafka event which is consumed to update a Redis cache, immediately broadcasting to clients via WebSockets. I decoupled the ML predictions into a separate Python service using XGBoost, and integrated an AI commentary pipeline to run asynchronously so it doesn't block the core scoring loop."

**2 Minutes**
"CricPulse AI is built to demonstrate how I handle high-throughput, real-time systems. I started with a React frontend using Redux Toolkit for state management and Vite for tooling. For the backend, I used FastAPI because its native async support is perfect for WebSockets. The core challenge was separating the read and write models—I used a CQRS pattern. When a scorer adds a ball, it hits PostgreSQL and emits a Kafka event. A consumer picks this up, computes the new match state, pushes it to Redis, and broadcasts it. This means the read-heavy WebSocket clients never touch the primary SQL database. I also containerized the entire stack with Docker multi-stage builds and secured it with proper environment configurations."

---

## 2. Architecture & Design Questions

**Q: Why did you use Kafka instead of just broadcasting straight from FastAPI?**
*Answer:* I needed to decouple the scoring (write) from the broadcasting (read) to enforce CQRS. If I broadcast directly, any failure in WebSocket handling or ML prediction could block the scorer. By dropping the event onto a Kafka topic (`live-match-events`), multiple consumers (WebSockets, Analytics, ML) can process the event asynchronously at their own pace.

**Q: Why PostgreSQL and Redis together?**
*Answer:* PostgreSQL guarantees ACID compliance for the match's source of truth (every ball, wicket, etc.). Redis acts as the Read Model. It holds the pre-computed live match state so that when thousands of clients connect, they read from memory (Redis) rather than executing expensive `SELECT COUNT(*)` queries on PostgreSQL.

**Q: How do you guarantee the order of ball events in Kafka?**
*Answer:* I use the `match_id` as the partition key. Kafka guarantees strict ordering within a partition. So while different matches might process in parallel across partitions, all events for a single match are processed exactly in the order they occurred.

---

## 3. Machine Learning Questions

**Q: How does the Win Probability model work?**
*Answer:* It's an XGBoost Classifier trained on features like current run rate, required run rate, wickets fallen, and target score. I decoupled it into a separate `ml-service` to allow independent scaling. The API returns the probability of Team 1 winning, and the frontend renders this as a momentum meter.

**Q: What happens if the ML service goes down?**
*Answer:* The ML service has a deterministic heuristic fallback built-in. If the XGBoost model file isn't available or fails, it falls back to a math-based calculation (comparing required run rate to current run rate) so the frontend still gets a reasonable prediction without crashing.

---

## 4. WebSockets & Real-time Questions

**Q: How do you handle dead WebSocket connections?**
*Answer:* The FastAPI Connection Manager catches `Exception` or `WebSocketDisconnect` during broadcast and removes the dead socket from the in-memory room set (`match_id` rooms). I also implemented reconnection logic in the React frontend using a custom `useWebSocket` hook with exponential backoff.

**Q: Does your WebSocket setup scale horizontally?**
*Answer:* In the current implementation, WebSockets are managed in-memory per FastAPI pod. To scale horizontally across multiple pods, I would use Redis Pub/Sub so that a message published to Redis is broadcasted by all FastAPI pods to their respective connected clients.

---

## 5. Security & Deployment

**Q: How is the app secured?**
*Answer:* I use JWT for stateless authentication. In production, the `SECRET_KEY` is strictly required from environment variables (validated using Pydantic `model_validator`). The Dockerfiles use multi-stage builds and run the application as a non-root user (`cricpulse`) to minimize the attack surface.

**Q: How are database schema changes managed?**
*Answer:* I use Alembic. The database schema is strictly version-controlled, meaning I can run `alembic upgrade head` in CI/CD before deploying the new backend version, ensuring the DB is always in sync with the SQLAlchemy models.
