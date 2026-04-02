#!/usr/bin/env bash

set -u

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

status=0

echo "IB paper trading preflight"
echo "python=${PYTHON_BIN}"
echo "host=${IB_HOST}"
echo "port=${IB_PORT}"
echo

if "$PYTHON_BIN" -V >/dev/null 2>&1; then
  echo "[OK] Python is available: $("$PYTHON_BIN" -V 2>&1)"
else
  echo "[FAIL] Python is not available at ${PYTHON_BIN}"
  status=1
fi

if "$PYTHON_BIN" - <<'PY' >/dev/null 2>&1
import importlib.util, sys
mods = ["ib_insync", "tzdata"]
missing = [m for m in mods if importlib.util.find_spec(m) is None]
sys.exit(1 if missing else 0)
PY
then
  echo "[OK] Required Python packages are installed: ib_insync, tzdata"
else
  echo "[FAIL] Missing one or more required Python packages: ib_insync, tzdata"
  status=1
fi

if "$PYTHON_BIN" - <<'PY' >/dev/null 2>&1
from zoneinfo import ZoneInfo
ZoneInfo("US/Eastern")
PY
then
  echo "[OK] US/Eastern timezone data is available"
else
  echo "[FAIL] US/Eastern timezone data is unavailable"
  status=1
fi

if nc -z "$IB_HOST" "$IB_PORT" >/dev/null 2>&1; then
  echo "[OK] IB API port is reachable at ${IB_HOST}:${IB_PORT}"
else
  echo "[FAIL] IB API port is not reachable at ${IB_HOST}:${IB_PORT}"
  status=1
fi

echo
if [[ "$status" -eq 0 ]]; then
  echo "READY: this machine is ready for IB paper trading checks."
else
  echo "NOT READY: fix the failed checks above before the US session opens."
fi

exit "$status"
