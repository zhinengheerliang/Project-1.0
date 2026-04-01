from dataclasses import dataclass


@dataclass(frozen=True)
class StrategyConfig:
    ema_period: int = 20
    atr_period: int = 14
    opening_range_bars: int = 6
    max_opening_reversal_bars: int = 12
    max_pullback_bars: int = 5
    breakout_lookback: int = 20
    range_lookback: int = 8
    stop_atr_buffer: float = 0.18
    risk_per_trade: float = 0.0035
    max_holding_bars: int = 20
    max_trades_per_day: int = 5
    max_daily_loss_pct: float = 0.01
    enable_opening_reversal: bool = False
    enable_trend_pullback: bool = True
    enable_breakout_pullback: bool = True
    open_window_start: str = "09:35"
    open_window_end: str = "11:30"
    late_window_start: str = "13:30"
    late_window_end: str = "15:55"
    initial_equity: float = 100000.0
    point_value: float = 1.0


@dataclass(frozen=True)
class BacktestConfig:
    strategy: StrategyConfig = StrategyConfig()
