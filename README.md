# Brooks Price Action for SPY 5m

This repository contains a practical research and implementation workflow for
an intraday trading model based on Al Brooks' price action framework.

## Current recommendation

`v2.4` is the current recommended main strategy.

Why `v2.4` is the current default:

- trend pullbacks
- breakout pullbacks
- opening reversals are disabled by default

The reasoning is simple: across the iterative TradingView tests, the most
practical rule-based path was to emphasize continuation setups and reduce early
countertrend noise.

Recommended TradingView script:

- `tradingview/brooks_spy_v2_4.pine`

Recommended strategy document:

- `docs/strategy_v2_4.md`

Older versions are kept in the repository as research history.

## Project layout

- `docs/README.md`: version guide and document index
- `docs/strategy_v2_4.md`: current recommended main strategy
- `docs/ib_paper_trading.md`: IB paper-trading workflow for the v2.4 strategy
- `docs/strategy_v1.md` to `docs/strategy_v2_3.md`: historical iterations
- `tradingview/`: Pine Script strategy versions
- `src/brooks_spy/`: rule engine, backtester, and CLI entry point
- `data/`: place `SPY` 5-minute CSV files here

## Data format

The backtester expects a CSV with a header containing at least these columns:

- `timestamp`
- `open`
- `high`
- `low`
- `close`
- `volume`

Timestamp should be in ISO-like format, for example:

```text
2024-01-02 09:30:00
```

The parser treats timestamps as naive strings and does not convert timezones.
For the first version, provide regular-session 5-minute bars only.

Suggested file path:

```text
data/spy_5m.csv
```

## Quick start

Run:

```bash
python3 -m src.brooks_spy.main --csv data/spy_5m.csv
```

Optional flags:

```bash
python3 -m src.brooks_spy.main --csv data/spy_5m.csv --risk-per-trade 0.005 --max-bars 5000
```

## IB paper trading

There is now a conservative IB execution scaffold for the `v2.4` strategy.

Documentation:

- `docs/ib_paper_trading.md`

Connection test:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --connect-only
```

Dry-run paper workflow:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run
```

Dry-run watch mode:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run --watch --poll-interval 30
```

Unattended current-session dry-run:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run --watch --auto-session --poll-interval 30 --log-file logs/ib_watch_today.log
```

This unattended mode is intentionally still `dry-run`. Automatic entry orders
exist, but you should validate with `dry-run` first.

Paper-order execution mode:

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --paper-orders --watch --auto-session --poll-interval 30 --log-file logs/ib_paper_orders.log
```

This mode uses market entry plus attached take-profit and stop-loss orders, and
it flattens any remaining SPY position near `15:55 ET`.

## Current scope

Implemented:

- bar classification
- EMA and ATR calculations
- session opening range tracking
- Brooks-style setup detectors
- simple position sizing and trade management
- summary statistics
- multiple TradingView strategy iterations through `v2.4`
- IB paper-trading scaffold for the `v2.4` strategy

Not yet implemented:

- walk-forward optimization
- machine learning ranking
- portfolio support
- live broker execution
- timezone-aware session filtering

## Notes

This code is a research scaffold, not investment advice. It is intentionally
conservative and designed to be easy to inspect and refine.
