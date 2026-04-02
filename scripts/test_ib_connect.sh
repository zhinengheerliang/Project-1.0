#!/usr/bin/env bash

set -euo pipefail

PYTHON_BIN="${PYTHON_BIN:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x ".venv/bin/python3" ]]; then
    PYTHON_BIN=".venv/bin/python3"
  else
    PYTHON_BIN="python3"
  fi
fi

IB_HOST="${IB_HOST:-127.0.0.1}"
IB_PORT="${IB_PORT:-7497}"
IB_CLIENT_ID="${IB_CLIENT_ID:-24}"

echo "Testing IB API connection on ${IB_HOST}:${IB_PORT} clientId=${IB_CLIENT_ID}"
echo "Python: ${PYTHON_BIN}"

exec "$PYTHON_BIN" -m src.brooks_spy.ib_cli \
  --host "$IB_HOST" \
  --port "$IB_PORT" \
  --client-id "$IB_CLIENT_ID" \
  --connect-only
