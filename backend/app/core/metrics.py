from prometheus_client import Counter, Histogram, Gauge, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response
import time

# Metrics
REQUEST_COUNT = Counter(
    "api_requests_total", "Total count of requests", ["method", "endpoint", "http_status"]
)
REQUEST_LATENCY = Histogram(
    "api_request_latency_seconds", "Request latency", ["method", "endpoint"]
)
ACTIVE_WS_CONNECTIONS = Gauge(
    "active_websocket_connections", "Number of active websocket connections", ["match_id"]
)
KAFKA_MESSAGES_PRODUCED = Counter(
    "kafka_messages_produced_total", "Total kafka messages produced", ["topic"]
)
ML_INFERENCE_LATENCY = Histogram(
    "ml_inference_latency_seconds", "ML Model inference latency"
)

def metrics_middleware(app):
    @app.middleware("http")
    async def track_metrics(request, call_next):
        start_time = time.time()
        response = await call_next(request)
        latency = time.time() - start_time
        
