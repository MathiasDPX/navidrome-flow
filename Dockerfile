# syntax=docker/dockerfile:1
FROM python:3.12-slim-bookworm

ARG VERSION=dev

LABEL org.opencontainers.image.title="navidrome-flow" \
      org.opencontainers.image.description="Generate Navidrome playlists from Python code" \
      org.opencontainers.image.source="https://github.com/MathiasDPX/navidrome-flow" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.licenses="LicenseRef-MITNC-1.1"

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    TZ=Europe/Paris

WORKDIR /app

# tzdata is required so the scheduler honours the TIMEZONE variable
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends tzdata \
    && rm -rf /var/lib/apt/lists/*

# Dependencies first so code changes don't invalidate this layer
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Run as an unprivileged user, with an empty /app/playlists meant to be
# mounted at runtime
RUN useradd --create-home --uid 1000 --shell /usr/sbin/nologin app \
    && mkdir -p /app/playlists \
    && chown -R app:app /app/playlists

COPY --chown=app:app navidrome_flow ./navidrome_flow

# Keep the license notice with every distributed image (MITNC-1.1, Section 1)
COPY --chown=app:app LICENSE ./LICENSE

USER app

CMD ["python", "-m", "navidrome_flow"]
