# SPY 5m Brooks Strategy v1

Historical note: `v1` is retained as the first iteration. `v2.4` is the
current recommended main strategy.

## Objective

Build a testable intraday strategy for `SPY` 5-minute data using a reduced set
of Al Brooks price action ideas.

Version 1 prioritizes:

- interpretability
- setup quality over trade frequency
- strict risk control
- clean separation between market state and signal generation

## Core principles adapted from Brooks

Brooks' framework is difficult to automate in full because many concepts are
contextual. The most practical compromise is:

1. classify the market state
2. identify a small set of recurring setups
3. score setups using structure, momentum, and location
4. only execute when reward/risk is acceptable

## Market states

Each bar is evaluated against a simple state model:

- `trend_bull`
- `trend_bear`
- `range`
- `breakout_mode`

These are not meant to be perfect labels. They are decision filters.

### Bull trend bias

Typical conditions:

- price above `EMA20`
- rising `EMA20`
- at least two recent bullish trend bars
- no repeated closes below `EMA20`

### Bear trend bias

Typical conditions:

- price below `EMA20`
- falling `EMA20`
- at least two recent bearish trend bars
- no repeated closes above `EMA20`

### Trading range bias

Typical conditions:

- overlapping bars
- alternating bar direction
- weak closes
- repeated tests of both sides of a recent range

### Breakout mode

Typical conditions:

- recent compression
- small bars near support or resistance
- multiple failed attempts to reverse
- market near opening range edge or prior swing extreme

## Tradable setups

Version 1 uses three setups.

### 1. Opening reversal

Long example:

- early selloff in the first 12 bars of the day
- price reaches the lower opening range region or a session extreme
- one strong bullish reversal bar or two consecutive bullish closes
- follow-through confirms buyers

Short example is symmetric.

### 2. Trend pullback

Long example:

- existing bull trend bias
- pullback lasts 1 to 5 bars
- pullback is shallow versus the prior impulse
- trigger appears as a `High 1` / `High 2` style continuation

Short example is symmetric.

### 3. Breakout pullback

Long example:

- breakout above opening range or recent swing high
- breakout bar closes strongly
- pullback lasts 1 to 3 bars
- pullback holds above breakout origin or retraces only modestly
- renewed bullish signal triggers entry

Short example is symmetric.

## Execution model

### Entry

- enter on the close of the signal bar
- only one position at a time
- one unit per signal after risk-based sizing

### Initial stop

- long: below signal low minus a small ATR buffer
- short: above signal high plus a small ATR buffer

### Targets

- target 1 at `1R`
- target 2 at `2R`

Version 1 exits the full position at `2R` if reached first; otherwise it uses:

- stop loss
- end-of-day exit
- time stop after a configurable number of bars

## Risk rules

- default risk per trade: `0.5%` of equity
- max one open position
- no averaging down
- force flat at end of session

Future versions should add:

- max daily loss
- stop trading after losing streak
- volatility regime reduction

## Data assumptions

- `SPY` regular-session 5-minute bars
- OHLCV CSV
- no overnight bars in the initial dataset

## Research roadmap

### Phase 1

- validate each setup independently
- inspect trades manually
- tune only large structural thresholds

### Phase 2

- add prior-day levels
- add VWAP
- add measured-move targets
- separate opening session from midday session

### Phase 3

- convert rule outputs into feature vectors
- train a ranking model on top of setup candidates
- keep rule engine as the primary gate

## Success criteria

The strategy is worth extending only if out-of-sample results show:

- positive expectancy
- controlled drawdown
- setup-level stability
- acceptable performance after cost assumptions
