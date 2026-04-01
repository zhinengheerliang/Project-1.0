from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class Bar:
    timestamp: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    session_date: str
    bar_index_in_session: int


@dataclass
class Signal:
    name: str
    direction: str
    entry: float
    stop: float
    reason: str
    confidence: float


@dataclass
class Position:
    direction: str
    entry_price: float
    stop_price: float
    target_price: float
    size: float
    entry_timestamp: str
    signal_name: str
    bars_held: int = 0


@dataclass
class Trade:
    entry_timestamp: str
    exit_timestamp: str
    direction: str
    signal_name: str
    entry_price: float
    exit_price: float
    stop_price: float
    target_price: float
    size: float
    pnl: float
    bars_held: int
    exit_reason: str


@dataclass
class FeatureSnapshot:
    ema: Optional[float]
    atr: Optional[float]
    vwap: Optional[float]
    bull_trend_bias: bool
    bear_trend_bias: bool
    in_range: bool
    session_open: Optional[float]
    prev_day_high: Optional[float]
    prev_day_low: Optional[float]
    opening_range_high: Optional[float]
    opening_range_low: Optional[float]
    recent_swing_high: Optional[float]
    recent_swing_low: Optional[float]
