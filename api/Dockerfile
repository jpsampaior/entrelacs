FROM ghcr.io/astral-sh/uv:python3.14-trixie-slim

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    UV_CACHE_DIR=/tmp/uv-cache \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app
RUN groupadd --system app && useradd --system --gid app --home-dir /app app

COPY pyproject.toml uv.lock .python-version ./
RUN --mount=type=cache,target=/tmp/uv-cache uv sync --locked --no-install-project

COPY . .
RUN --mount=type=cache,target=/tmp/uv-cache uv sync --locked

# The image runs as a non-root user that cannot write to /app: `uv run` must
# not re-sync, and pytest must not write its cache there.
ENV UV_NO_SYNC=1 \
    PYTEST_ADDOPTS="-p no:cacheprovider"

USER app
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && python -m wellbeing.seed && exec uvicorn wellbeing.main:create_app --factory --host 0.0.0.0 --port 8000"]
