from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .config import BacktestConfig
from .models import Bar, Position, Trade
from .strategy import BrooksSPYStrategy


@dataclass
class BacktestResult:
    trades: List[Trade]
    final_equity: float
    total_return: float
    win_rate: float
    profit_factor: float
    max_drawdown: float


class Backtester:
    def __init__(self, config: BacktestConfig):
        self.config = config
        self.strategy = BrooksSPYStrategy(config.strategy)

    def run(self, bars: List[Bar]) -> BacktestResult:
        ctx = self.strategy.build_context(bars)
        equity = self.config.strategy.initial_equity
        peak_equity = equity
        max_drawdown = 0.0
        trades: List[Trade] = []
        position: Optional[Position] = None
        current_session: Optional[str] = None
        session_start_equity = equity
        trades_today = 0

        for index, bar in enumerate(bars):
            if bar.session_date != current_session:
                current_session = bar.session_date
                session_start_equity = equity
                trades_today = 0

            if position is not None:
                exited = self._maybe_exit(position, bar)
                if exited is not None:
                    trades.append(exited)
                    equity += exited.pnl
                    peak_equity = max(peak_equity, equity)
                    if peak_equity > 0:
                        drawdown = (peak_equity - equity) / peak_equity
                        max_drawdown = max(max_drawdown, drawdown)
                    position = None

            if position is None:
                day_loss_limit = session_start_equity * self.config.strategy.max_daily_loss_pct
                can_open_trade = (
                    trades_today < self.config.strategy.max_trades_per_day
                    and equity > session_start_equity - day_loss_limit
                )
                signal = self.strategy.generate_signal(ctx, index) if can_open_trade else None
                if signal is not None:
                    risk_per_share = abs(signal.entry - signal.stop)
                    if risk_per_share > 0:
                        dollars_at_risk = equity * self.config.strategy.risk_per_trade
                        size = max(dollars_at_risk / risk_per_share, 1.0)
                        reward = risk_per_share * 2.0
                        target = (
                            signal.entry + reward
                            if signal.direction == "long"
                            else signal.entry - reward
                        )
                        position = Position(
                            direction=signal.direction,
                            entry_price=signal.entry,
                            stop_price=signal.stop,
                            target_price=target,
                            size=size,
                            entry_timestamp=bar.timestamp,
                            signal_name=signal.name,
                        )
                        trades_today += 1
            elif position is not None:
                position.bars_held += 1

            if position is not None and self._is_session_end(bars, index):
                exit_price = bar.close
                trades.append(self._close_position(position, bar, exit_price, "end_of_day"))
                equity += trades[-1].pnl
                peak_equity = max(peak_equity, equity)
                if peak_equity > 0:
                    drawdown = (peak_equity - equity) / peak_equity
                    max_drawdown = max(max_drawdown, drawdown)
                position = None

        if position is not None and bars:
            last_bar = bars[-1]
            trades.append(self._close_position(position, last_bar, last_bar.close, "final_bar"))
            equity += trades[-1].pnl
            peak_equity = max(peak_equity, equity)
            if peak_equity > 0:
                drawdown = (peak_equity - equity) / peak_equity
                max_drawdown = max(max_drawdown, drawdown)

        gross_profit = sum(trade.pnl for trade in trades if trade.pnl > 0)
        gross_loss = abs(sum(trade.pnl for trade in trades if trade.pnl < 0))
        win_count = sum(1 for trade in trades if trade.pnl > 0)

        return BacktestResult(
            trades=trades,
            final_equity=equity,
            total_return=(equity / self.config.strategy.initial_equity) - 1.0,
            win_rate=(win_count / len(trades)) if trades else 0.0,
            profit_factor=(gross_profit / gross_loss) if gross_loss > 0 else 0.0,
            max_drawdown=max_drawdown,
        )

    def _maybe_exit(self, position: Position, bar: Bar) -> Optional[Trade]:
        if position.direction == "long":
            if bar.low <= position.stop_price:
                return self._close_position(position, bar, position.stop_price, "stop")
            if bar.high >= position.target_price:
                return self._close_position(position, bar, position.target_price, "target")
        else:
            if bar.high >= position.stop_price:
                return self._close_position(position, bar, position.stop_price, "stop")
            if bar.low <= position.target_price:
                return self._close_position(position, bar, position.target_price, "target")

        if position.bars_held >= self.config.strategy.max_holding_bars:
            return self._close_position(position, bar, bar.close, "time_stop")
        return None

    def _close_position(
        self, position: Position, bar: Bar, exit_price: float, reason: str
    ) -> Trade:
        if position.direction == "long":
            pnl = (exit_price - position.entry_price) * position.size
        else:
            pnl = (position.entry_price - exit_price) * position.size

        return Trade(
            entry_timestamp=position.entry_timestamp,
            exit_timestamp=bar.timestamp,
            direction=position.direction,
            signal_name=position.signal_name,
            entry_price=position.entry_price,
            exit_price=exit_price,
            stop_price=position.stop_price,
            target_price=position.target_price,
            size=position.size,
            pnl=pnl,
            bars_held=position.bars_held,
            exit_reason=reason,
        )

    def _is_session_end(self, bars: List[Bar], index: int) -> bool:
        if index == len(bars) - 1:
            return True
        return bars[index].session_date != bars[index + 1].session_date
