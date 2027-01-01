FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends git && rm -rf /var/lib/apt/lists/*
RUN useradd --create-home --uid 10001 gateway
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY gateway/ gateway/
COPY downstream/ downstream/
COPY scripts/ scripts/
RUN mkdir -p workspace/project audit approvals && chown -R gateway workspace audit approvals

USER gateway
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "gateway.server"]