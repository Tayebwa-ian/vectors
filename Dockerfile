FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml uv.lock ./
COPY cli/ cli/
COPY tests/ tests/
COPY .kilo/board/ .kilo/board/

RUN pip install uv && uv sync --frozen

CMD ["uv", "run", "pytest", "-q"]
