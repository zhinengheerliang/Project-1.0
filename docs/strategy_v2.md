# SPY 5m Brooks Strategy v2

Historical note: `v2` is retained as an intermediate iteration. `v2.4` is the
current recommended main strategy.

## Why v2 exists

Version 1 produced too many low-quality trades and lost money in TradingView
testing. The biggest weaknesses were:

- too much midday exposure
- weak location filters
- breakouts with insufficient follow-through
- average loss larger than average win

Version 2 is designed to trade less often and only at stronger decision points.

## Main changes from v1

### 1. Trade only in higher-quality time windows

Allowed windows:

- opening continuation / reversal window: `09:35-11:00 ET`
- late-session trend window: `14:30-15:55 ET`

Avoided window:

- midday chop between `11:00-14:30 ET`

### 2. Require key-location confluence

Longs should form near at least one of:

- VWAP
- opening range low
- previous day low
- session open

Shorts should form near at least one of:

- VWAP
- opening range high
- previous day high
- session open

### 3. Stronger trend filter

Bull trend bias now prefers:

- price above `EMA20`
- price above VWAP
- rising `EMA20`
- at least two recent bullish trend bars

Bear trend bias is symmetric.

### 4. Stricter breakout definition

Breakout trades now require:

- breakout bar larger than recent average
- breakout closes near the extreme
- breakout beyond opening range and recent swing level
- follow-through / shallow pullback only

### 5. Daily damage control

Version 2 adds:

- max daily loss in percent of equity
- cap on trades per day
- automatic flat near session end

## Setups retained in v2

The model still uses the same three Brooks-style families, but with tighter
filters:

- opening reversal
- trend pullback
- breakout pullback

## Expected impact

The goal of v2 is not a higher win rate by itself. The goal is to improve the
trader's equation by:

- reducing weak setups
- improving location quality
- improving average win / average loss
- cutting intraday overtrading

## Next validation checks

After rerunning TradingView backtests, compare v1 and v2 on:

- total trades
- net profit
- profit factor
- max drawdown
- average trade
- long-only and short-only breakdown

If v2 still loses money, the next step should be setup-level decomposition,
especially separating:

- opening reversals from trend pullbacks
- long trades from short trades
- opening session from late-session trades
