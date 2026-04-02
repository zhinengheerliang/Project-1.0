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
IB_SYMBOL="${IB_SYMBOL:-SPY}"
POLL_INTERVAL="${POLL_INTERVAL:-30}"
LOG_FILE="${LOG_FILE:-logs/ib_paper_orders.log}"

mkdir -p "$(dirname "$LOG_FILE")"

echo "Starting IB paper-order watch for ${IB_SYMBOL} on ${IB_HOST}:${IB_PORT} clientId=${IB_CLIENT_ID}"
echo "Python: ${PYTHON_BIN}"
echo "Log file: ${LOG_FILE}"

exec "$PYTHON_BIN" -m src.brooks_spy.ib_cli \
  --host "$IB_HOST" \
  --port "$IB_PORT" \
  --client-id "$IB_CLIENT_ID" \
  --symbol "$IB_SYMBOL" \
  --paper-orders \
  --watch \
  --auto-session \
  --poll-interval "$POLL_INTERVAL" \
  --log-file "$LOG_FILE"
