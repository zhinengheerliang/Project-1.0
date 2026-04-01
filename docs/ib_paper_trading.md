# IB Paper Trading

## Purpose

This project now includes a safe execution scaffold for running the `v2.4`
strategy against an Interactive Brokers paper account through the IB API.

The default posture is conservative:

- paper account only
- `SPY` only
- live trading disabled unless explicitly requested
- optional dry-run mode that logs signals without sending orders

## Requirements

Before using the IB execution layer, confirm the following in Trader
Workstation or IB Gateway:

- API access is enabled
- socket connections are allowed
- the paper account is logged in
- the port is known
  - common values are `7497` for TWS paper
  - common values are `4002` for IB Gateway paper

You also need the Python package `ib_insync` available in the environment.

## Recommended first run

Start with a connection test:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --connect-only
```

Then run a dry-run paper session:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run
```

Then optionally start watch mode:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run --watch --poll-interval 30
```

To let the system run unattended for the current US regular session and stop
after the session closes, use:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run --watch --auto-session --poll-interval 30 --log-file logs/ib_watch_today.log
```

## Safety model

The execution scaffold enforces:

- `SPY` as the only tradable symbol
- paper-mode only by default
- one position at a time
- v2.4 risk sizing
- log-first workflow
- bracket-style protection with take-profit and stop-loss orders when `--paper-orders` is enabled
- session cutoff flattening near `15:55 ET`

## Current limitations

- not verified against the user's live IB API environment from within this sandbox
- no persistent order database yet
- no reconnect supervision yet
- no multi-symbol support
- designed for paper trading first

## Paper execution mode

When you are ready to let the strategy submit real paper-account orders, use
watch mode together with auto-session control:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --paper-orders --watch --auto-session --poll-interval 30 --log-file logs/ib_paper_orders.log
```

This mode now includes:

- market entry
- attached take-profit order
- attached stop-loss order
- one-position-at-a-time protection
- session-cutoff flattening before the close

It still does not include reconnect supervision or persistent trade recovery
after a process restart, so paper validation should continue before any further
automation.

## Suggested rollout

1. connect-only test
2. dry-run signal logging
3. dry-run watch mode
4. paper orders enabled with bracket exits
5. extended paper evaluation
