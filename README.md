# Whoop FastMCP Server (Python)

A modular MCP server that connects to the Whoop Developer API using OAuth2 and exposes Whoop health tools through the official Python MCP SDK (`FastMCP`).

## Tools

- `get_recovery`
- `get_sleep`
- `get_strain`
- `get_resting_heart_rate`
- `get_profile`
- `get_sleep_need`
- `get_workout_history`
- `get_hr_zones`
- `get_health_metrics`
- `get_historical_cycles`

## Setup (running locally)

1. Install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Copy and edit environment variables:

```bash
cp .env.example .env
```

3. Fill `.env` values:

- `WHOOP_CLIENT_ID`
- `WHOOP_CLIENT_SECRET`
- `WHOOP_REFRESH_TOKEN`
- `WHOOP_ACCESS_TOKEN` (optional initial token)
- `WHOOP_REDIRECT_URI` (must match your Whoop app redirect URI)
- `WHOOP_ENV_FILE` (optional, defaults to `.env`; used to persist rotated tokens)

You can keep the default API/token URLs unless Whoop changes them.

## Run

```bash
python server.py
```

The server runs with FastMCP's default transport (`stdio`) when launched as a local MCP server.

## Project Structure

- `config.py` - environment loading and validation
- `whoop_client.py` - async Whoop API client + token refresh handling
- `tools/` - MCP tool modules grouped by domain (recovery, sleep, strain, user, workout, historical)
- `server.py` - FastMCP app wiring and executable entrypoint
