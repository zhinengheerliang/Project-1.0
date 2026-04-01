# SPY 5m Brooks Strategy v2.4

Status: `v2.4` is the current recommended main strategy in this repository.

## Why v2.4 exists

Version 2.3 made the strategy easier to diagnose, but the user asked for a
directly usable next iteration rather than another research-only round.

Version 2.4 is a converged default profile based on the strongest practical
assumption we can make from the prior tests:

- keep the v2.2/v2.3 core
- de-emphasize opening reversals
- focus on continuation structures that are easier to systematize

## Main design choice

Opening reversals remain available in the code, but they are disabled by
default. The strategy now defaults to:

- trend pullbacks
- breakout pullbacks

This is a deliberate simplification. For a rule-based Brooks adaptation, these
two setup families are more robust and easier to validate than early-session
countertrend reversals.

## What changed from v2.3

### 1. Default setup profile

- `Enable Opening Reversal = false`
- `Enable Trend Pullback = true`
- `Enable Breakout Pullback = true`

### 2. Slightly cleaner participation rules

- max trades per day reduced from `6` to `5`
- opening and late windows remain unchanged
- daily loss control remains unchanged

### 3. Slightly firmer continuation bias

Trend and breakout continuation filters are kept, but the strategy now avoids
being too eager to fire every possible qualifying event.

## Intent

Version 2.4 is meant to be:

- more practical than v2.3
- less noisy than v1
- more active than v2/v2.1
- easier to interpret than a fully blended all-on profile

## Next expectation

If v2.4 still produces too few trades, the next step should not be another
small blend tweak. It should be one of:

- a dedicated trend-pullback strategy
- a dedicated breakout-pullback strategy
- a larger-date-range backtest
