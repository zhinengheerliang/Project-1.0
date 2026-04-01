# SPY 5m Brooks Strategy v2.1

Historical note: `v2.1` is retained as an intermediate iteration. `v2.4` is
the current recommended main strategy.

## Why v2.1 exists

Version 2 solved the overtrading problem but became too restrictive. The result
was a backtest with almost no trades, which is safer than v1 but not yet useful
for evaluation.

Version 2.1 keeps the structural improvements from v2 while reopening a small
number of additional setups.

## Changes from v2

### 1. Slightly wider time windows

- opening window widened from `09:35-11:00 ET` to `09:35-11:30 ET`
- late-session window widened from `14:30-15:55 ET` to `14:00-15:55 ET`

This should recover some higher-quality setups without reintroducing the full
midday chop of v1.

### 2. More flexible daily participation

- max trades per day increased from `2` to `4`
- daily loss guard remains active

The intent is to increase sample size while preserving damage control.

### 3. Softer pullback constraints

Trend pullbacks may now:

- touch or slightly pierce `EMA20`
- touch or slightly pierce VWAP
- trigger on a stronger continuation close instead of a stricter breakout-only bar

### 4. Softer breakout gating

Breakout bars no longer need to exceed both opening range and prior-day levels.
Exceeding one major reference level is enough if:

- the bar is large
- the close is strong
- follow-through remains intact

### 5. Slightly tighter profit target than v2

Version 2.1 uses `2.0R` instead of `2.2R` to reduce the chance of turning solid
intraday moves into missed exits.

## Goal of v2.1

The goal is to move the strategy from:

- too loose and loss-making in v1
- too tight and nearly inactive in v2

to a middle ground where:

- trades occur often enough to evaluate
- setup quality remains meaningfully filtered
- average trade and drawdown improve versus v1

## What to compare after rerun

- v1 vs v2 vs v2.1 trade count
- profit factor
- max drawdown
- average trade
- long-only vs short-only behavior

If v2.1 still fails, the next move should be to isolate one setup family at a
time rather than continuing to blend them all in one strategy.
