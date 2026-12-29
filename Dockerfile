# syntax=docker/dockerfile:1
FROM python:3.14-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /uvx /bin/

ARG VERSION=dev

LABEL org.opencontainers.image.title="navidrome-flow" \
      org.opencontainers.image.description="Generate Navidrome playlists from Python code" \
      org.opencontainers.image.source="https://github.com/MathiasDPX/navidrome-flow" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.licenses="LicenseRef-MITNC-1.1"

# Compile bytecode now; let uv own the venv instead of the system interpreter
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PATH="/app/.venv/bin:$PATH" \
    TZ=Europe/Paris

WORKDIR /app

# tzdata is required so the scheduler honours the TIMEZONE variable
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

# Dependencies first (from the lockfile, no dev deps, no self install) so code
# changes don't invalidate this layer
COPY pyproject.toml uv.lock README.md LICENSE ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev --no-install-project

# Run as an unprivileged user, with an empty /app/playlists meant to be
# mounted at runtime
RUN useradd --create-home --uid 1000 --shell /usr/sbin/nologin app \
    && mkdir -p /app/playlists \
    && chown -R app:app /app/playlists

# Install the project itself, then drop uv for good
COPY --chown=app:app navidrome_flow ./navidrome_flow
RUN uv sync --locked --no-dev \
    && rm -f /bin/uv /bin/uvx

USER app

CMD ["navidrome-flow"]
