# Strategy Docs

## Current recommended strategy

`v2.4` is the current recommended main strategy.

Use:

- [strategy_v2_4.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_4.md)
- [brooks_spy_v2_4.pine](/home/lnc/文档/Poject.1.0/tradingview/brooks_spy_v2_4.pine)

## Why v2.4 is the default

The strategy iterations converged toward a simpler continuation-focused model:

- keep `Trend Pullback`
- keep `Breakout Pullback`
- disable `Opening Reversal` by default

This is the cleanest rule-based Brooks adaptation currently in the repository.

## Version map

- `v1`: first practical translation of Brooks concepts into a testable system
- `v2`: stronger filters, less midday exposure
- `v2.1`: reopened a few opportunities after v2 became too restrictive
- `v2.2`: added more continuation logic and second-entry structures
- `v2.3`: research/diagnostic version with setup toggles
- `v2.4`: current recommended main strategy

## Reading order

If you only want the current strategy:

1. [strategy_v2_4.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_4.md)

If you want the research trail:

1. [strategy_v1.md](/home/lnc/文档/Poject.1.0/docs/strategy_v1.md)
2. [strategy_v2.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2.md)
3. [strategy_v2_1.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_1.md)
4. [strategy_v2_2.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_2.md)
5. [strategy_v2_3.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_3.md)
6. [strategy_v2_4.md](/home/lnc/文档/Poject.1.0/docs/strategy_v2_4.md)
