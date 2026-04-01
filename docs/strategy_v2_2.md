# SPY 5m Brooks Strategy v2.2

Historical note: `v2.2` is retained as an intermediate iteration. `v2.4` is
the current recommended main strategy.

## Why v2.2 exists

Version 2.1 finally turned positive, but it still produced only two trades.
That is not enough to evaluate whether the strategy has a repeatable edge.

Version 2.2 is designed to increase sample size while keeping the strong risk
controls introduced in v2 and v2.1.

## Main changes from v2.1

### 1. More trade opportunities, but only in structured contexts

Version 2.2 increases opportunity mainly by adding continuation variants rather
than by removing risk controls.

New emphasis:

- `High 2` / `Low 2` style second-entry continuation logic
- looser follow-through requirement after strong breakouts
- slightly wider afternoon participation

### 2. Time windows

- opening window stays `09:35-11:30 ET`
- late window widens from `14:00-15:55 ET` to `13:30-15:55 ET`

### 3. Daily participation

- max trades per day increases from `4` to `6`
- max daily loss remains intact

### 4. Pullback logic

Trend pullbacks now allow:

- more common two-leg pullbacks
- a softer `High 2` / `Low 2` continuation confirmation
- modest intrabar overlap around EMA and VWAP

### 5. Breakout logic

Breakout pullbacks now allow:

- a second-entry continuation after the first breakout pauses
- modestly weaker but still above-average breakout bars
- shallower structure-based resumption instead of only immediate continuation

### 6. Reward target

Version 2.2 keeps a `2.0R` framework, because the priority right now is
obtaining a reliable sample size rather than maximizing per-trade payoff.

## Goal of v2.2

Move from:

- positive but almost inactive

to:

- still selective
- statistically testable
- risk-contained

## Validation threshold

Version 2.2 is only worth keeping if the next test produces:

- materially more trades than v2.1
- positive or near-flat expectancy after costs
- no major expansion in drawdown

If it fails, the next step should be setup decomposition:

- opening reversal only
- trend pullback only
- breakout pullback only
