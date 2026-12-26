FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-install-project --no-dev

COPY src ./src
COPY alembic ./alembic
COPY alembic.ini ./
RUN uv sync --frozen --no-dev

EXPOSE 8000

# migrate the DB, create the first gestionnaire (if configured), then start the API
CMD ["sh", "-c", "uv run alembic upgrade head && uv run python -m smartlogi.seed && uv run uvicorn smartlogi.main:app --host 0.0.0.0 --port 8000"]
