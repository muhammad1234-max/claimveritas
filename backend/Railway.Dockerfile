FROM ghcr.io/astral-sh/uv:0.13.7 AS uv
FROM python:3.11-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
# This image always uses the explicitly configured DATABASE_URL, and stops if it is missing.
ENV CLAIMVERITAS_ENV=production UV_LINK_MODE=copy PATH="/app/.venv/bin:$PATH" PYTHONPATH=/app
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY backend/app ./app
COPY backend/alembic.ini ./
COPY scripts ./scripts
COPY data ./data
RUN python scripts/zoning_db.py validate && useradd --create-home appuser
USER appuser
CMD ["sh", "-ec", "alembic -x target=production upgrade head && python scripts/zoning_db.py import --target production && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
