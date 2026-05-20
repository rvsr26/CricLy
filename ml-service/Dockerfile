FROM python:3.10-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY ml-service/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Run training script if model doesn't exist
RUN python scripts/train_model.py || true

CMD ["uvicorn", "ml-service.api.main:app", "--host", "0.0.0.0", "--port", "8001"]
