from __future__ import annotations

import argparse

from .backtest import Backtester
from .config import BacktestConfig, StrategyConfig
from .data import load_bars_from_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run Brooks SPY 5m backtest.")
    parser.add_argument("--csv", required=True, help="Path to OHLCV CSV file.")
    parser.add_argument(
        "--risk-per-trade",
        type=float,
        default=0.0035,
        help="Fraction of equity risked per trade.",
    )
    parser.add_argument(
        "--max-bars",
        type=int,
        default=None,
        help="Optional cap on loaded bars for faster iteration.",
    )
    return parser


def format_pct(value: float) -> str:
    return f"{value * 100:.2f}%"


def main() -> None:
    args = build_parser().parse_args()
    strategy_config = StrategyConfig(risk_per_trade=args.risk_per_trade)
    config = BacktestConfig(strategy=strategy_config)
    bars = load_bars_from_csv(args.csv, max_bars=args.max_bars)
    result = Backtester(config).run(bars)

    print("Brooks SPY 5m Backtest (v2.4 default profile)")
    print(f"Bars: {len(bars)}")
    print(f"Trades: {len(result.trades)}")
    print(f"Final equity: {result.final_equity:.2f}")
    print(f"Total return: {format_pct(result.total_return)}")
    print(f"Win rate: {format_pct(result.win_rate)}")
    print(f"Profit factor: {result.profit_factor:.2f}")
    print(f"Max drawdown: {format_pct(result.max_drawdown)}")

    if result.trades:
        print("\nRecent trades:")
        for trade in result.trades[-5:]:
            print(
                f"{trade.entry_timestamp} -> {trade.exit_timestamp} "
                f"{trade.signal_name} {trade.direction} pnl={trade.pnl:.2f} "
                f"reason={trade.exit_reason}"
            )


if __name__ == "__main__":
    main()
