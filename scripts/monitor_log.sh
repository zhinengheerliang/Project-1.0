#!/usr/bin/env bash

set -euo pipefail

LOG_FILE="${LOG_FILE:-logs/ib_watch_today.log}"

mkdir -p "$(dirname "$LOG_FILE")"
touch "$LOG_FILE"

echo "Monitoring log: ${LOG_FILE}"

exec tail -f "$LOG_FILE"
