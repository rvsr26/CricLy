# Stage 1: Builder
FROM python:3.10-slim as builder

WORKDIR /app
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY ml-service/requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Stage 2: Runtime
FROM python:3.10-slim

# Create non-root user
RUN groupadd -r cricpulse && useradd -r -g cricpulse cricpulse

WORKDIR /app
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .

RUN pip install --no-cache /wheels/*

COPY --chown=cricpulse:cricpulse ml-service /app/ml-service

RUN chown -R cricpulse:cricpulse /app
USER cricpulse

ENV PYTHONPATH=/app
EXPOSE 8001
CMD ["uvicorn", "ml-service.api.main:app", "--host", "0.0.0.0", "--port", "8001"]
