#!/usr/bin/env bash
set -euo pipefail
PORT="${PORT:-8000}"
# Build the seed corpus through a loopback-only API process, never through the public listener.
KRUSHI_READ_ONLY=0 uvicorn backend.main:app --host 127.0.0.1 --port "$PORT" &
bootstrap_pid=$!
for _ in $(seq 1 90); do
  if curl --fail --silent "http://127.0.0.1:${PORT}/api/status" >/dev/null; then break; fi
  if ! kill -0 "$bootstrap_pid" 2>/dev/null; then wait "$bootstrap_pid"; exit 1; fi
  sleep 1
done
if ! curl --fail --silent "http://127.0.0.1:${PORT}/api/status" >/dev/null; then
  kill "$bootstrap_pid" 2>/dev/null || true
  wait "$bootstrap_pid" || true
  echo 'Bootstrap API did not become ready.' >&2
  exit 1
fi
python scripts/seed_corpus.py "http://127.0.0.1:${PORT}"
kill "$bootstrap_pid" 2>/dev/null || true
wait "$bootstrap_pid" 2>/dev/null || true
exec uvicorn backend.main:app --host 0.0.0.0 --port "$PORT"
