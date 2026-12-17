#!/bin/sh
set -eu
if [ "$(uname -s)" = "Darwin" ] && [ "$(sysctl -n hw.optional.arm64 2>/dev/null || echo 0)" = "1" ]; then
  exec arch -arm64 python3 -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
fi
exec python3 -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
