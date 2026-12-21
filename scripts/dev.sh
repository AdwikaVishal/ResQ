#!/usr/bin/env bash
set -euo pipefail

# RESQ local dev helper
# Usage: ./scripts/dev.sh [backend|frontend|db|test]

cmd="${1:-all}"

case "$cmd" in
  db)
    echo "Starting Postgres + PostGIS (local dev only)..."
    docker compose up -d
    ;;
  backend)
    echo "Starting backend..."
    cd backend
    source .venv/bin/activate
    uvicorn app.main:app --reload --port 8000
    ;;
  frontend)
    echo "Starting frontend..."
    cd frontend
    npm run dev
    ;;
  test)
    echo "Running tests..."
    cd backend && pytest
    cd ../frontend && npm run test
    ;;
  *)
    echo "Usage: $0 {db|backend|frontend|test}"
    exit 1
    ;;
esac