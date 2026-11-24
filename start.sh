#!/usr/bin/env bash
# One-command start: API on :8000, UI on :5173
set -e
ROOT="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python3.11 -m venv .venv
  .venv/bin/pip install -U pip
  .venv/bin/pip install -e ".[dev]"
fi

if [[ ! -d frontend/node_modules ]]; then
  (cd frontend && npm install)
fi

cleanup() {
  kill "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "Starting API → http://localhost:8000"
"$ROOT/.venv/bin/uvicorn" main:app --reload --port 8000 --app-dir "$ROOT/backend" &
BACKEND_PID=$!

echo "Starting UI  → http://localhost:5173"
(cd frontend && npm run dev -- --host) &
FRONTEND_PID=$!

echo ""
echo "Open http://localhost:5173 in your browser."
echo "Press Ctrl+C to stop."
wait
