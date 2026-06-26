FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --requirement requirements.txt

COPY . .

RUN addgroup --system bot \
    && adduser --system --ingroup bot bot \
    && mkdir -p /data \
    && chown -R bot:bot /app /data

USER bot
WORKDIR /data

CMD ["python", "-m", "app.main"]
