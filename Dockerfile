# IntakeAssist public demo image (Task 13). One container: FastAPI on 127.0.0.1:8001
# (never public) and Streamlit on 0.0.0.0:$PORT. Secrets come from the environment only
# (.dockerignore keeps .env out). Built and run locally; deployed by Render (render.yaml).
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /usr/local/bin/

ENV PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" \
    DEMO_MODE=true \
    PORT=8501

RUN useradd --create-home --uid 10001 app
WORKDIR /app

# Dependencies first (cached layer), then the project.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY README.md ./
COPY src ./src
COPY rules ./rules
COPY data ./data
COPY db ./db
COPY .streamlit ./.streamlit
COPY scripts/start.sh scripts/seed.py ./scripts/
RUN uv sync --frozen --no-dev \
 && mkdir -p /app/.cache/llm \
 && chown -R app:app /app/.cache

USER app

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s --retries=3 \
  CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8501') + '/_stcore/health', timeout=4)"

CMD ["sh", "scripts/start.sh"]
