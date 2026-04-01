from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .config import StrategyConfig
from .indicators import atr, ema, session_vwap
from .models import Bar, FeatureSnapshot, Signal


def _bar_range(bar: Bar) -> float:
    return max(bar.high - bar.low, 1e-9)


def _body_size(bar: Bar) -> float:
    return abs(bar.close - bar.open)


def is_bull_trend_bar(bar: Bar) -> bool:
    return bar.close > bar.open and _body_size(bar) / _bar_range(bar) >= 0.55


def is_bear_trend_bar(bar: Bar) -> bool:
    return bar.close < bar.open and _body_size(bar) / _bar_range(bar) >= 0.55


def is_strong_bull_close(bar: Bar) -> bool:
    return (bar.high - bar.close) / _bar_range(bar) <= 0.28


def is_strong_bear_close(bar: Bar) -> bool:
    return (bar.close - bar.low) / _bar_range(bar) <= 0.28


@dataclass
class StrategyContext:
    bars: List[Bar]
    ema_values: List[Optional[float]]
    atr_values: List[Optional[float]]
    vwap_values: List[Optional[float]]
    session_open_values: List[Optional[float]]
    prev_day_high_values: List[Optional[float]]
    prev_day_low_values: List[Optional[float]]
    config: StrategyConfig

    def features_at(self, index: int) -> FeatureSnapshot:
        ema_value = self.ema_values[index]
        atr_value = self.atr_values[index]
        vwap_value = self.vwap_values[index]

        bull_trend_bias = self._bull_trend_bias(index)
        bear_trend_bias = self._bear_trend_bias(index)
        in_range = self._range_bias(index)
        opening_high, opening_low = self._opening_range(index)
        swing_high, swing_low = self._recent_swing_levels(index)

        return FeatureSnapshot(
            ema=ema_value,
            atr=atr_value,
            vwap=vwap_value,
            bull_trend_bias=bull_trend_bias,
            bear_trend_bias=bear_trend_bias,
            in_range=in_range,
            session_open=self.session_open_values[index],
            prev_day_high=self.prev_day_high_values[index],
            prev_day_low=self.prev_day_low_values[index],
            opening_range_high=opening_high,
            opening_range_low=opening_low,
            recent_swing_high=swing_high,
            recent_swing_low=swing_low,
        )

    def _opening_range(self, index: int) -> tuple[Optional[float], Optional[float]]:
        session_date = self.bars[index].session_date
        session_bars = [
            bar for bar in self.bars[: index + 1] if bar.session_date == session_date
        ]
        if not session_bars:
            return None, None
        opening = session_bars[: self.config.opening_range_bars]
        if not opening:
            return None, None
        return max(b.high for b in opening), min(b.low for b in opening)

    def _recent_slice(self, index: int, lookback: int) -> List[Bar]:
        start = max(0, index - lookback + 1)
        return self.bars[start : index + 1]

    def _bull_trend_bias(self, index: int) -> bool:
        if index < 2:
            return False
        ema_value = self.ema_values[index]
        prior_ema = self.ema_values[index - 1]
        vwap_value = self.vwap_values[index]
        if ema_value is None or prior_ema is None or vwap_value is None:
            return False
        recent = self._recent_slice(index, 4)
        bull_count = sum(1 for bar in recent if is_bull_trend_bar(bar))
        closes_above = sum(1 for bar in recent if bar.close >= ema_value)
        return (
            self.bars[index].close > ema_value
            and self.bars[index].close >= vwap_value - 0.15 * (self.atr_values[index] or 0.0)
            and ema_value >= prior_ema
            and bull_count >= 2
            and closes_above >= 2
        )

    def _bear_trend_bias(self, index: int) -> bool:
        if index < 2:
            return False
        ema_value = self.ema_values[index]
        prior_ema = self.ema_values[index - 1]
        vwap_value = self.vwap_values[index]
        if ema_value is None or prior_ema is None or vwap_value is None:
            return False
        recent = self._recent_slice(index, 4)
        bear_count = sum(1 for bar in recent if is_bear_trend_bar(bar))
        closes_below = sum(1 for bar in recent if bar.close <= ema_value)
        return (
            self.bars[index].close < ema_value
            and self.bars[index].close <= vwap_value + 0.15 * (self.atr_values[index] or 0.0)
            and ema_value <= prior_ema
            and bear_count >= 2
            and closes_below >= 2
        )

    def _range_bias(self, index: int) -> bool:
        recent = self._recent_slice(index, self.config.range_lookback)
        if len(recent) < self.config.range_lookback:
            return False
        overlap_count = 0
        alternating = 0
        for i in range(1, len(recent)):
            current = recent[i]
            prev = recent[i - 1]
            if current.high >= prev.low and current.low <= prev.high:
                overlap_count += 1
            if (current.close - current.open) * (prev.close - prev.open) < 0:
                alternating += 1
        return overlap_count >= len(recent) - 2 and alternating >= len(recent) // 2

    def _recent_swing_levels(self, index: int) -> tuple[Optional[float], Optional[float]]:
        recent = self._recent_slice(index, self.config.breakout_lookback)
        if not recent:
            return None, None
        return max(bar.high for bar in recent), min(bar.low for bar in recent)


class BrooksSPYStrategy:
    def __init__(self, config: StrategyConfig):
        self.config = config

    def build_context(self, bars: List[Bar]) -> StrategyContext:
        closes = [bar.close for bar in bars]
        vwap_values = session_vwap(bars)
        session_open_values: List[Optional[float]] = []
        prev_day_high_values: List[Optional[float]] = []
        prev_day_low_values: List[Optional[float]] = []
        prior_session_high: Optional[float] = None
        prior_session_low: Optional[float] = None
        current_session: Optional[str] = None
        current_session_open: Optional[float] = None
        current_session_high: Optional[float] = None
        current_session_low: Optional[float] = None

        for bar in bars:
            if bar.session_date != current_session:
                if current_session is not None:
                    prior_session_high = current_session_high
                    prior_session_low = current_session_low
                current_session = bar.session_date
                current_session_open = bar.open
                current_session_high = bar.high
                current_session_low = bar.low
            else:
                current_session_high = max(current_session_high or bar.high, bar.high)
                current_session_low = min(current_session_low or bar.low, bar.low)

            session_open_values.append(current_session_open)
            prev_day_high_values.append(prior_session_high)
            prev_day_low_values.append(prior_session_low)

        return StrategyContext(
            bars=bars,
            ema_values=ema(closes, self.config.ema_period),
            atr_values=atr(bars, self.config.atr_period),
            vwap_values=vwap_values,
            session_open_values=session_open_values,
            prev_day_high_values=prev_day_high_values,
            prev_day_low_values=prev_day_low_values,
            config=self.config,
        )

    def generate_signal(self, ctx: StrategyContext, index: int) -> Optional[Signal]:
        if index < max(self.config.ema_period, self.config.atr_period):
            return None

        detectors = []
        if self.config.enable_opening_reversal:
            detectors.append(self._detect_opening_reversal)
        if self.config.enable_trend_pullback:
            detectors.append(self._detect_trend_pullback)
        if self.config.enable_breakout_pullback:
            detectors.append(self._detect_breakout_pullback)

        for detector in detectors:
            signal = detector(ctx, index)
            if signal is not None:
                return signal
        return None

    def is_trade_window_active(self, bar: Bar) -> bool:
        time_part = bar.timestamp.split(" ")[1][:5]
        return (
            self.config.open_window_start <= time_part <= self.config.open_window_end
            or self.config.late_window_start <= time_part <= self.config.late_window_end
        )

    def _near_level(
        self, price: float, level: Optional[float], atr_value: float, atr_multiple: float
    ) -> bool:
        if level is None:
            return False
        return abs(price - level) <= atr_value * atr_multiple

    def _detect_opening_reversal(
        self, ctx: StrategyContext, index: int
    ) -> Optional[Signal]:
        bar = ctx.bars[index]
        if not self.is_trade_window_active(bar):
            return None
        if bar.bar_index_in_session > self.config.max_opening_reversal_bars:
            return None
        if index < 2:
            return None

        current_features = ctx.features_at(index)
        opening_high = current_features.opening_range_high
        opening_low = current_features.opening_range_low
        atr_value = current_features.atr
        vwap_value = current_features.vwap
        if opening_high is None or opening_low is None or atr_value is None or vwap_value is None:
            return None

        recent = ctx.bars[index - 2 : index + 1]
        near_support = (
            self._near_level(bar.low, vwap_value, atr_value, 0.35)
            or self._near_level(bar.low, opening_low, atr_value, 0.30)
            or self._near_level(bar.low, current_features.prev_day_low, atr_value, 0.40)
            or self._near_level(bar.low, current_features.session_open, atr_value, 0.35)
        )
        near_resistance = (
            self._near_level(bar.high, vwap_value, atr_value, 0.35)
            or self._near_level(bar.high, opening_high, atr_value, 0.30)
            or self._near_level(bar.high, current_features.prev_day_high, atr_value, 0.40)
            or self._near_level(bar.high, current_features.session_open, atr_value, 0.35)
        )

        if (
            sum(1 for b in recent[:2] if is_bear_trend_bar(b)) >= 1
            and is_bull_trend_bar(bar)
            and is_strong_bull_close(bar)
            and near_support
            and bar.close >= vwap_value - 0.08 * atr_value
        ):
            stop = bar.low - self.config.stop_atr_buffer * atr_value
            return Signal(
                name="opening_reversal_long",
                direction="long",
                entry=bar.close,
                stop=stop,
                reason="early selloff reversed from lower opening range",
                confidence=0.58,
            )

        if (
            sum(1 for b in recent[:2] if is_bull_trend_bar(b)) >= 1
            and is_bear_trend_bar(bar)
            and is_strong_bear_close(bar)
            and near_resistance
            and bar.close <= vwap_value + 0.08 * atr_value
        ):
            stop = bar.high + self.config.stop_atr_buffer * atr_value
            return Signal(
                name="opening_reversal_short",
                direction="short",
                entry=bar.close,
                stop=stop,
                reason="early rally reversed from upper opening range",
                confidence=0.58,
            )
        return None

    def _detect_trend_pullback(
        self, ctx: StrategyContext, index: int
    ) -> Optional[Signal]:
        bar = ctx.bars[index]
        if not self.is_trade_window_active(bar):
            return None
        features = ctx.features_at(index)
        atr_value = features.atr
        ema_value = features.ema
        vwap_value = features.vwap
        if atr_value is None or ema_value is None or vwap_value is None or index < 5:
            return None

        recent = ctx.bars[index - 5 : index + 1]
        low2_long = (
            recent[-3].low < recent[-4].low
            and recent[-2].low >= recent[-3].low
            and bar.close > recent[-2].high
            and bar.close > recent[-2].close
        )
        high2_short = (
            recent[-3].high > recent[-4].high
            and recent[-2].high <= recent[-3].high
            and bar.close < recent[-2].low
            and bar.close < recent[-2].close
        )

        if features.bull_trend_bias:
            pullback_bars = [b for b in recent[:-1] if b.close <= b.open]
            if 1 <= len(pullback_bars) <= self.config.max_pullback_bars:
                if (
                    min(b.low for b in recent[:-1]) >= ema_value - 0.55 * atr_value
                    and min(b.low for b in recent[:-1]) >= vwap_value - 0.55 * atr_value
                    and is_bull_trend_bar(bar)
                    and is_strong_bull_close(bar)
                    and ((bar.close > recent[-2].close and bar.high >= recent[-2].high) or low2_long)
                ):
                    stop = min(b.low for b in pullback_bars + [bar]) - (
                        self.config.stop_atr_buffer * atr_value
                    )
                    return Signal(
                        name="trend_pullback_long",
                        direction="long",
                        entry=bar.close,
                        stop=stop,
                        reason="bull trend resumed after shallow pullback",
                        confidence=0.6,
                    )

        if features.bear_trend_bias:
            pullback_bars = [b for b in recent[:-1] if b.close >= b.open]
            if 1 <= len(pullback_bars) <= self.config.max_pullback_bars:
                if (
                    max(b.high for b in recent[:-1]) <= ema_value + 0.55 * atr_value
                    and max(b.high for b in recent[:-1]) <= vwap_value + 0.55 * atr_value
                    and is_bear_trend_bar(bar)
                    and is_strong_bear_close(bar)
                    and ((bar.close < recent[-2].close and bar.low <= recent[-2].low) or high2_short)
                ):
                    stop = max(b.high for b in pullback_bars + [bar]) + (
                        self.config.stop_atr_buffer * atr_value
                    )
                    return Signal(
                        name="trend_pullback_short",
                        direction="short",
                        entry=bar.close,
                        stop=stop,
                        reason="bear trend resumed after shallow pullback",
                        confidence=0.6,
                    )
        return None

    def _detect_breakout_pullback(
        self, ctx: StrategyContext, index: int
    ) -> Optional[Signal]:
        bar = ctx.bars[index]
        if not self.is_trade_window_active(bar):
            return None
        features = ctx.features_at(index)
        atr_value = features.atr
        ema_value = features.ema
        vwap_value = features.vwap
        if (
            atr_value is None
            or ema_value is None
            or vwap_value is None
            or index < 3
        ):
            return None

        opening_high = features.opening_range_high
        opening_low = features.opening_range_low
        prev_day_high = features.prev_day_high
        prev_day_low = features.prev_day_low
        if opening_high is None or opening_low is None:
            return None

        trigger_bar = ctx.bars[index - 1]
        second_entry_bar = ctx.bars[index - 2] if index >= 2 else None
        long_breakout_bar = (
            is_bull_trend_bar(trigger_bar)
            and is_strong_bull_close(trigger_bar)
            and (trigger_bar.high - trigger_bar.low) >= self._average_range(ctx, index - 1) * 1.0
            and (
                trigger_bar.close > opening_high
                or (prev_day_high is not None and trigger_bar.close > prev_day_high)
            )
            and trigger_bar.close > (ctx.vwap_values[index - 1] or trigger_bar.close)
        )
        short_breakout_bar = (
            is_bear_trend_bar(trigger_bar)
            and is_strong_bear_close(trigger_bar)
            and (trigger_bar.high - trigger_bar.low) >= self._average_range(ctx, index - 1) * 1.0
            and (
                trigger_bar.close < opening_low
                or (prev_day_low is not None and trigger_bar.close < prev_day_low)
            )
            and trigger_bar.close < (ctx.vwap_values[index - 1] or trigger_bar.close)
        )

        second_entry_long = (
            second_entry_bar is not None
            and index >= 2
            and (
                is_bull_trend_bar(second_entry_bar)
                and is_strong_bull_close(second_entry_bar)
                and (
                    second_entry_bar.close > opening_high
                    or (prev_day_high is not None and second_entry_bar.close > prev_day_high)
                )
            )
            and bar.low >= trigger_bar.close - 0.65 * atr_value
            and bar.close > bar.open
            and bar.close >= ema_value - 0.10 * atr_value
            and bar.high >= trigger_bar.high
        )
        second_entry_short = (
            second_entry_bar is not None
            and index >= 2
            and (
                is_bear_trend_bar(second_entry_bar)
                and is_strong_bear_close(second_entry_bar)
                and (
                    second_entry_bar.close < opening_low
                    or (prev_day_low is not None and second_entry_bar.close < prev_day_low)
                )
            )
            and bar.high <= trigger_bar.close + 0.65 * atr_value
            and bar.close < bar.open
            and bar.close <= ema_value + 0.10 * atr_value
            and bar.low <= trigger_bar.low
        )

        if (
            ((long_breakout_bar and bar.low >= trigger_bar.close - 0.60 * atr_value) or second_entry_long)
            and bar.close > bar.open
            and bar.close >= ema_value - 0.10 * atr_value
            and bar.close >= vwap_value - 0.15 * atr_value
        ):
            stop = min(trigger_bar.low, bar.low) - self.config.stop_atr_buffer * atr_value
            return Signal(
                name="breakout_pullback_long",
                direction="long",
                entry=bar.close,
                stop=stop,
                reason="strong breakout held and resumed higher",
                confidence=0.62,
            )

        if (
            ((short_breakout_bar and bar.high <= trigger_bar.close + 0.60 * atr_value) or second_entry_short)
            and bar.close < bar.open
            and bar.close <= ema_value + 0.10 * atr_value
            and bar.close <= vwap_value + 0.15 * atr_value
        ):
            stop = max(trigger_bar.high, bar.high) + self.config.stop_atr_buffer * atr_value
            return Signal(
                name="breakout_pullback_short",
                direction="short",
                entry=bar.close,
                stop=stop,
                reason="strong downside breakout held and resumed lower",
                confidence=0.62,
            )

        return None

    def _average_range(self, ctx: StrategyContext, index: int, lookback: int = 10) -> float:
        start = max(0, index - lookback + 1)
        sample = ctx.bars[start : index + 1]
        if not sample:
            return 0.0
        return sum(bar.high - bar.low for bar in sample) / len(sample)
