# SPY 5m Brooks Strategy v2.3

Historical note: `v2.3` is retained as a diagnostic iteration. `v2.4` is the
current recommended main strategy.

## Why v2.3 exists

Version 2.2 is the best blended version so far, but it still does not produce
enough trades to confidently establish a durable edge. At this stage, blindly
loosening filters further is less useful than understanding which setup family
is actually contributing performance.

Version 2.3 focuses on diagnosis and controlled A/B testing.

## Core idea

Keep the v2.2 structure, but add switches so the user can test:

- long-only vs short-only
- opening reversal only
- trend pullback only
- breakout pullback only
- blended combinations

This makes the strategy useful as a research instrument rather than only as a
single monolithic rule bundle.

## New capabilities in v2.3

### 1. Direction toggles

- enable long trades
- enable short trades

This helps identify directional asymmetry in SPY intraday behavior.

### 2. Setup toggles

- enable opening reversals
- enable trend pullbacks
- enable breakout pullbacks

### 3. Optional setup labels

The script now tags entries by setup family so trade interpretation is easier
when reviewing the chart.

### 4. Minor execution refinement

v2.3 keeps the v2.2 risk model but slightly improves structure handling so the
diagnostic results are cleaner:

- stop and target calculation remain setup-agnostic
- time-stop and end-of-day exits remain unchanged

## Recommended test matrix

Run these in TradingView:

1. all setups, both directions
2. opening reversal only
3. trend pullback only
4. breakout pullback only
5. long-only all setups
6. short-only all setups

## Goal

The goal of v2.3 is not necessarily better performance immediately. The goal is
to learn which components deserve to survive into v2.4.

## Decision rule after v2.3

Promote only the setup families that show:

- positive expectancy
- acceptable drawdown
- enough trades to evaluate

Disable or rewrite the rest.
