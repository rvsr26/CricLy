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

# format code in metrics.py with Prettier (2026-05-05 18:58:52 +0530)
