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

The default `risk-per-trade` is now `0.005`.

If you want the fastest first run with the sample file already included in this
repository:

```bash
python3 -m src.brooks_spy.main --csv data/sample_spy_5m.csv
```

## 中文启动说明

### 1. 最快跑通方式

仓库里已经自带示例数据，可以先直接跑：

```bash
python3 -m src.brooks_spy.main --csv data/sample_spy_5m.csv
```

或者使用一键脚本：

```bash
bash scripts/run_backtest.sh
```

默认会读取 `data/sample_spy_5m.csv`。如果你已经准备好了自己的数据文件，
推荐放到 `data/spy_5m.csv`，然后执行：

```bash
python3 -m src.brooks_spy.main --csv data/spy_5m.csv --risk-per-trade 0.005 --max-bars 5000
```

也可以通过环境变量覆盖一键脚本的默认参数：

```bash
CSV=data/spy_5m.csv RISK_PER_TRADE=0.005 MAX_BARS=5000 bash scripts/run_backtest.sh
```

### 2. 回测时怎么看结果

回测命令会直接在终端输出这些关键信息：

- `Bars`
- `Trades`
- `Final equity`
- `Total return`
- `Win rate`
- `Profit factor`
- `Max drawdown`
- `Recent trades`

### 3. IB paper 监控怎么启动

在启动前，请先确认：

- TWS 或 IB Gateway 已登录 paper account
- API access 已开启
- 端口正确
  - TWS paper 常见是 `7497`
  - IB Gateway paper 常见是 `4002`
- 当前 Python 环境已安装 `ib_insync`

先做连接测试：

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --connect-only
```

如果只是想观察信号，不发送订单，推荐先跑 dry-run watch：

```bash
bash scripts/watch_ib_dry_run.sh
```

这个脚本默认等价于：

```bash
python3 -m src.brooks_spy.ib_cli --host 127.0.0.1 --port 7497 --client-id 24 --dry-run --watch --auto-session --poll-interval 30 --log-file logs/ib_watch_today.log
```

如需改参数，也可以通过环境变量覆盖：

```bash
IB_HOST=127.0.0.1 IB_PORT=4002 IB_CLIENT_ID=30 POLL_INTERVAL=15 LOG_FILE=logs/ib_watch_gateway.log bash scripts/watch_ib_dry_run.sh
```

如果你准备让策略在 IB 模拟账户里自动提交 paper orders，可以使用：

```bash
bash scripts/watch_ib_paper_orders.sh
```

### 4. 怎么监控运行状态

开盘前建议先做一次预检：

```bash
bash scripts/check_ib_ready.sh
```

如果你使用 IB Gateway paper 常见端口 `4002`：

```bash
IB_PORT=4002 bash scripts/check_ib_ready.sh
```

最简单的方式是直接看日志：

```bash
bash scripts/monitor_log.sh
```

默认监控：

```text
logs/ib_watch_today.log
```

如果你要监控 paper 下单日志：

```bash
LOG_FILE=logs/ib_paper_orders.log bash scripts/monitor_log.sh
```

日志里常见内容包括：

- `No v2.4 signal`
- `Signal=...`
- `ORDER SENT: ...`
- `Existing SPY bracket/order workflow still active`
- 收盘前自动 flatten 的提示

### 5. 一套推荐使用顺序

```text
1. 先跑 ./scripts/run_backtest.sh
2. 再做 IB connect-only 测试
3. 然后跑 bash scripts/watch_ib_dry_run.sh
4. 开盘前跑 bash scripts/check_ib_ready.sh
5. 最后用 bash scripts/monitor_log.sh 持续盯日志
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
