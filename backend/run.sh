#!/usr/bin/env bash
# Start the FastAPI backend (REST API + OAuth). Run from the backend/ directory
# after installing requirements into a virtualenv.
set -euo pipefail
cd "$(dirname "$0")"
exec uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
