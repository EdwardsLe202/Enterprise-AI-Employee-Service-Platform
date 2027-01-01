FROM python:3.12-slim AS base
WORKDIR /workspace
ENV PATH="/workspace/.venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS build
COPY --from=ghcr.io/astral-sh/uv:0.11.29 /uv /usr/local/bin/uv
COPY pyproject.toml uv.lock ./
COPY services/api/pyproject.toml services/api/
RUN uv sync --locked --package employee-api --no-dev --no-install-workspace
COPY services/api/app services/api/app

FROM build AS test
COPY services/api/alembic.ini services/api/
COPY services/api/migrations services/api/migrations
COPY services/api/tests services/api/tests
RUN uv sync --locked --package employee-api
COPY fixtures/employee_data.py fixtures/invite.py fixtures/hr_login.py fixtures/show_schedule.py fixtures/
COPY tests/integration tests/integration
COPY fixtures/documents/sources.json fixtures/documents/manifest.json fixtures/documents/
COPY fixtures/documents/samples/ fixtures/documents/samples/
COPY scripts/documents/*.py scripts/documents/
COPY scripts/documents/content/*.psv scripts/documents/content/
COPY tests/documents/test_*.py tests/documents/

FROM build AS production-deps
RUN uv sync --locked --package employee-api --no-dev --no-editable

FROM base AS release
COPY --from=production-deps /workspace/.venv .venv
USER nobody
