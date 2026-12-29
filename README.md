<img src="./.github/images/icon.png" alt="navidrome-flow logo" title="navidrome-flow" align="right" height="60px" />

# Navidrome Flow

[![Build](https://img.shields.io/github/actions/workflow/status/MathiasDPX/navidrome-flow/docker.yml?style=flat-square)](https://github.com/MathiasDPX/navidrome-flow/actions/workflows/docker.yml)
[![Docker Pulls](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fghcr-badge.elias.eu.org%2Fapi%2FMathiasDPX%2Fnavidrome-flow&query=downloadCountRaw&style=flat-square&logo=docker&label=pulls)](https://github.com/MathiasDPX/navidrome-flow/pkgs/container/navidrome-flow)
[![License](https://img.shields.io/badge/License-MITNC--1.1-red?style=flat-square&logo=spdx&logoColor=white)](./LICENSE)

A small Docker app that generates Navidrome playlists with Python code

## Installation

1. Add this service to your `docker-compose.yml`

```yaml
flow:
    image: ghcr.io/mathiasdpx/navidrome-flow:latest
    container_name: navidrome-flow
    env_file: flow.env
    restart: unless-stopped
    volumes:
      - ./playlists:/app/playlists
```

2. Create a `flow.env`

```bash
# Server
NAVIDROME_URL="https://navidrome.example.com"
NAVIDROME_PORT=443
NAVIDROME_API_KEY="nds_..."

# Schedule
TIMEZONE="Europe/Paris"
SCHEDULE="0 5 * * *"
```

3. Create a `playlists/` folder and write a playlist. make it from scratch or take an example in [`examples/`](./examples/)
