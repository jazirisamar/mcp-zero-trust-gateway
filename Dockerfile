FROM python:3.13-slim

RUN useradd --create-home --uid 10001 gateway
WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY gateway/ gateway/
COPY downstream/ downstream/
COPY scripts/ scripts/

USER gateway
ENV PYTHONUNBUFFERED=1
CMD ["python", "-m", "gateway.server"]
