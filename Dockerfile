FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install ".[iceberg]"

RUN useradd --uid 1000 --create-home pipeline \
    && mkdir -p /data \
    && chown pipeline /data
USER pipeline

ENV OUTPUT_DIR=/data/parquet_output \
    WAREHOUSE_DIR=/data/warehouse

ENTRYPOINT ["pg-pipeline"]
CMD ["run"]
