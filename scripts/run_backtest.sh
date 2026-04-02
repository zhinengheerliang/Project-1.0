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

CSV="${CSV:-data/sample_spy_5m.csv}"
RISK_PER_TRADE="${RISK_PER_TRADE:-0.005}"
MAX_BARS="${MAX_BARS:-}"

cmd=(
  "$PYTHON_BIN" -m src.brooks_spy.main
  --csv "$CSV"
  --risk-per-trade "$RISK_PER_TRADE"
)

if [[ -n "$MAX_BARS" ]]; then
  cmd+=(--max-bars "$MAX_BARS")
fi

printf 'Running backtest with python=%s CSV=%s risk_per_trade=%s' "$PYTHON_BIN" "$CSV" "$RISK_PER_TRADE"
if [[ -n "$MAX_BARS" ]]; then
  printf ' max_bars=%s' "$MAX_BARS"
fi
printf '\n'

"${cmd[@]}"
