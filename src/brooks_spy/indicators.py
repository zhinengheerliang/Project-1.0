from __future__ import annotations

from typing import List, Optional

from .models import Bar


def ema(values: List[float], period: int) -> List[Optional[float]]:
    result: List[Optional[float]] = [None] * len(values)
    if period <= 0 or not values:
        return result

    multiplier = 2.0 / (period + 1.0)
    current: Optional[float] = None

    for i, value in enumerate(values):
        if current is None:
            current = value
        else:
            current = ((value - current) * multiplier) + current
        if i >= period - 1:
            result[i] = current
    return result


def true_ranges(bars: List[Bar]) -> List[float]:
    result: List[float] = []
    prev_close: Optional[float] = None
    for bar in bars:
        if prev_close is None:
            tr = bar.high - bar.low
        else:
            tr = max(
                bar.high - bar.low,
                abs(bar.high - prev_close),
                abs(bar.low - prev_close),
            )
        result.append(tr)
        prev_close = bar.close
    return result


def atr(bars: List[Bar], period: int) -> List[Optional[float]]:
    return ema(true_ranges(bars), period)


def session_vwap(bars: List[Bar]) -> List[Optional[float]]:
    result: List[Optional[float]] = []
    cumulative_pv = 0.0
    cumulative_volume = 0.0
    current_session: Optional[str] = None

    for bar in bars:
        if bar.session_date != current_session:
            current_session = bar.session_date
            cumulative_pv = 0.0
            cumulative_volume = 0.0

        typical_price = (bar.high + bar.low + bar.close) / 3.0
        cumulative_pv += typical_price * bar.volume
        cumulative_volume += bar.volume
        result.append(cumulative_pv / cumulative_volume if cumulative_volume > 0 else None)

    return result
